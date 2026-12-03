#!/usr/bin/env python3
"""Offline Lean build, axiom audit, and certificate rejection checks.

Pinned dependencies must already be provisioned from lake-manifest.json. The
script never runs `lake update`, installs a toolchain, or invokes a downloader.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
EXPECTED_TOOLCHAIN = "leanprover/lean4:v4.19.0"

sys.path.insert(0, str(PROJECT_ROOT))
from paper_workflow import runner  # noqa: E402


def run(args: list[str], *, cwd: Path, expect_success: bool,
        env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                            text=True, check=False)
    output = result.stdout + result.stderr
    if expect_success and result.returncode != 0:
        raise RuntimeError(f"command failed ({result.returncode}): {' '.join(args)}\n{output}")
    if not expect_success and result.returncode == 0:
        raise RuntimeError(f"invalid certificate unexpectedly compiled: {' '.join(args)}\n{output}")
    return result


def verify_locked_packages(manifest: dict) -> None:
    packages_dir = ROOT / manifest.get("packagesDir", ".lake/packages")
    for package in manifest.get("packages", []):
        name, revision = package.get("name"), package.get("rev")
        package_dir = packages_dir / name
        if not package_dir.is_dir():
            raise RuntimeError(f"offline verification requires preprovisioned package {name}")
        head = run(["git", "-C", str(package_dir), "rev-parse", "HEAD"],
                   cwd=ROOT, expect_success=True).stdout.strip()
        if head != revision:
            raise RuntimeError(f"package {name} is at {head}, expected locked revision {revision}")


def compiler_path() -> Path:
    result = run(["elan", "which", "lean"], cwd=ROOT, expect_success=True)
    path = Path(result.stdout.strip()).resolve()
    if not path.is_file():
        raise RuntimeError("pinned Lean compiler is missing")
    return path


def test_certificate_modules(lean: Path, allowed_axioms: list[str]) -> None:
    raw_path = run(["lake", "env", "printenv", "LEAN_PATH"], cwd=ROOT,
                   expect_success=True).stdout.strip()
    library_paths = [str((ROOT / item).resolve()) if not Path(item).is_absolute() else item
                     for item in raw_path.split(os.pathsep) if item]
    with tempfile.TemporaryDirectory(prefix="policy-loss-lean-test-") as temporary:
        work = Path(temporary)
        source = work / "Candidate.lean"
        source.write_text(
            "import PolicyLoss\n"
            "namespace CertificateFixture\n"
            "noncomputable def certificate := PolicyLoss.Examples.toyCertificate\n"
            "end CertificateFixture\n",
            encoding="utf-8")
        verify = work / "Verify.lean"
        verify.write_text(runner._lean_audit_wrapper("CertificateFixture.certificate", allowed_axioms),
                          encoding="utf-8")
        env = os.environ.copy()
        env["LEAN_PATH"] = os.pathsep.join([str(work), *library_paths])
        candidate = run([str(lean), f"--root={work}", "-o", str(work / "Candidate.olean"),
                         "-i", str(work / "Candidate.ilean"), "Candidate.lean"],
                        cwd=work, expect_success=True, env=env)
        verified = run([str(lean), f"--root={work}", "-o", str(work / "Verify.olean"),
                        "-i", str(work / "Verify.ilean"), "Verify.lean"],
                       cwd=work, expect_success=True, env=env)
        output = candidate.stdout + candidate.stderr + verified.stdout + verified.stderr
        if "LEAN_CERTIFICATE_AUDIT_OK" not in output:
            raise RuntimeError("valid certificate compiled but the generated axiom audit did not run")
        if "PolicyLoss.FiniteMDP.ClassBoundCertificate" not in output:
            raise RuntimeError("valid certificate type did not expose the required fixed-start certificate structure")

        missing_verify = work / "VerifyMissing.lean"
        missing_verify.write_text(runner._lean_audit_wrapper("Missing.certificate", allowed_axioms),
                                  encoding="utf-8")
        missing = run([str(lean), f"--root={work}", "-o", str(work / "VerifyMissing.olean"),
                       "-i", str(work / "VerifyMissing.ilean"), "VerifyMissing.lean"],
                      cwd=work, expect_success=False, env=env)
        if "Missing.certificate" not in (missing.stdout + missing.stderr):
            raise RuntimeError("missing theorem test failed for an unexpected reason")

        axiom_source = '''import PolicyLoss
namespace CertificateFixture
axiom fabricated_loss :
  PolicyLoss.Examples.toyMDP.fixedStartLoss
    PolicyLoss.Examples.toyPolicy 2 false ≤ PolicyLoss.Examples.toyCertificate.bound
noncomputable def certificate :=
  {PolicyLoss.Examples.toyCertificate with proves_bound := fabricated_loss}
end CertificateFixture
'''
        source.write_text(axiom_source, encoding="utf-8")
        run([str(lean), f"--root={work}", "-o", str(work / "Candidate.olean"),
             "-i", str(work / "Candidate.ilean"), "Candidate.lean"],
            cwd=work, expect_success=True, env=env)
        audited_axiom = run([str(lean), f"--root={work}", "-o", str(work / "VerifyAxiom.olean"),
                             "-i", str(work / "VerifyAxiom.ilean"), "Verify.lean"],
                            cwd=work, expect_success=False, env=env)
        if "LEAN_CERTIFICATE_AUDIT_FAILED" not in (audited_axiom.stdout + audited_axiom.stderr):
            raise RuntimeError("transitive unapproved-axiom test failed for an unexpected reason")


def test_invalid_source_rejection() -> None:
    base = {
        "id": "cert-test", "idea_id": "idea-test", "policy_class": "approximate-greedy",
        "theorem_name": "Certificate.loss", "initial_state": "rho0", "bound": "2 * delta",
        "assumptions": ["uniform value error"], "lean_source": "import PolicyLoss\n-- verified proof omitted here",
    }
    command_forbidden = {"#eval", "elab", "macro"}
    for forbidden in ("sorry", "admit", "axiom", "constant", "unsafe", "native_decide",
                      "#eval", "elab", "macro", "run_tac", "initialize"):
        suffix = f"\n{forbidden}" if forbidden in command_forbidden else f"\n-- {forbidden}"
        candidate = dict(base, lean_source=base["lean_source"] + suffix)
        try:
            runner._validate_lean_certificates({"lean_certificates": [candidate]}, {"idea-test"})
        except runner.WorkflowError:
            continue
        raise RuntimeError(f"forbidden Lean construct was accepted: {forbidden}")
    bad_import = dict(base, lean_source="import Untrusted.Dependency\n" + base["lean_source"])
    try:
        runner._validate_lean_certificates({"lean_certificates": [bad_import]}, {"idea-test"})
    except runner.WorkflowError:
        pass
    else:
        raise RuntimeError("unapproved Lean import root was accepted")


def main() -> int:
    toolchain = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()
    if toolchain != EXPECTED_TOOLCHAIN:
        raise RuntimeError(f"unexpected Lean toolchain {toolchain!r}; expected {EXPECTED_TOOLCHAIN!r}")

    manifest_path = ROOT / "lake-manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("lake-manifest.json is missing; resolve and pin dependencies before verification")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    verify_locked_packages(manifest)

    for args in (["lake", "build"], ["lake", "env", "lean", "Audit.lean"]):
        result = run(list(args), cwd=ROOT, expect_success=True)
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)

    invalid = run(["lake", "env", "lean", "tests/InvalidCertificate.lean"],
                  cwd=ROOT, expect_success=False)
    diagnostic = invalid.stdout + invalid.stderr
    if "unsolved goals" not in diagnostic or "False" not in diagnostic:
        raise RuntimeError("false certificate test failed for an unexpected reason:\n" + diagnostic)

    verifier_config = json.loads((ROOT / "verification-config.json").read_text(encoding="utf-8"))
    test_certificate_modules(compiler_path(), verifier_config["allowed_axioms"])
    test_invalid_source_rejection()
    print("PASS: pinned Lean build and axiom audit; false and missing certificates rejected; source policy enforced.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"certificate test failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
