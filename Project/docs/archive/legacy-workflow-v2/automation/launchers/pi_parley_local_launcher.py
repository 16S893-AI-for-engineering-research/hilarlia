#!/usr/bin/env python3
"""Local Pi launcher for workflow-v2.

This adapter is for operator convenience in a trusted local environment with MIT-Parley
configured in Pi. It is NOT a hardened sandbox implementation.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path: Path):
    return json.loads(path.read_text())


def dump(value):
    sys.stdout.write(json.dumps(value) + "\n")
    sys.stdout.flush()


def check(job_path: Path):
    """Fail closed: this convenience adapter does not enforce launcher controls.

    It must not claim isolation or budgets merely because the job requests them.
    Configure a separately reviewed sandbox launcher for live execution.
    """
    report = {
        "job_sha256": sha(job_path),
        "whole_process_isolation": False,
        "credentials_outside_workers": False,
        "read_only_inputs": False,
        "scoped_writes": False,
        "network_policy": False,
        "tool_budgets": False,
        "check_budgets_verified": False,
        "model_verified": False,
        "tools_verified": False,
        "effective_model": None,
        "details": {
            "profile": "local-pi-parley",
            "note": "No enforceable sandbox/backend is implemented by this adapter; live execution is disabled.",
        },
    }
    dump(report)
    return 2


def stream(cmd, cwd: Path):
    process = subprocess.Popen(cmd, cwd=str(cwd), stdin=subprocess.DEVNULL)
    return process.wait()


def run_agent(job: dict, prompt_path: Path):
    model = job["model"]
    thinking = model["thinking"]
    tools_req = list(job.get("permissions", {}).get("tools", []))
    mapping = {
        "read": "read",
        "grep": "grep",
        "find": "find",
        "ls": "ls",
        "edit": "edit",
        "write": "write",
        "file_hash": "read",
        "restricted_python": "bash",
        "approved_latex_build": "bash",
        "web_search": "bash",
        "web_read": "read",
        "pdf_render": "bash",
    }
    tools = sorted(set(mapping[t] for t in tools_req if t in mapping))
    if not tools:
        tools = ["read", "bash"]
    cmd = [
        "pi", "--mode", "json", "--no-session", "--no-context-files", "--no-approve",
        "--model", f"{model['model']}:{thinking}",
        "--tools", ",".join(tools),
        f"@{prompt_path}",
        "Execute the attached prompt exactly and return only the required JSON object.",
    ]
    # Forward Pi JSONL directly. The workflow runner enforces stream, time, and
    # tool-event limits; buffering here would defeat those limits and hide progress.
    return stream(cmd, Path.cwd())


def run_build(job: dict):
    run_root = Path.cwd()
    stage = job["stage"]
    variants = job["build_variants"]
    reports = []

    for variant in variants:
        with tempfile.TemporaryDirectory(prefix=f"wf-{stage}-{variant}-") as tmp:
            scratch = Path(tmp)
            if (run_root / "source").exists():
                shutil.copytree(run_root / "source", scratch / "source")
            if (run_root / "worktree").exists():
                shutil.copytree(run_root / "worktree", scratch / "worktree")

            main_rel = Path(job["main_tex"])
            build_cwd = scratch / main_rel.parent
            main_name = main_rel.name

            if variant == "highlight_disabled":
                local_defs = build_cwd / "LatexInclusion" / "Local-Definitions.tex"
                local_defs.parent.mkdir(parents=True, exist_ok=True)
                macro = job.get("revision_macro", "writerrevision")
                with local_defs.open("a") as f:
                    f.write(f"\n% local launcher disabled variant\n\\renewcommand{{\\{macro}}}[1]{{#1}}\n")

            out_dir = scratch / "build-out"
            out_dir.mkdir(parents=True, exist_ok=True)
            argv = [a.replace("{output_dir}", str(out_dir)).replace("{main_tex}", main_name) for a in job["build_argv"]]
            proc = subprocess.run(argv, cwd=str(build_cwd), text=True, capture_output=True)

            stem = Path(job["main_tex"]).stem
            produced_pdf = out_dir / f"{stem}.pdf"
            produced_log = out_dir / f"{stem}.log"
            if not produced_log.exists():
                produced_log.write_text((proc.stdout or "") + "\n" + (proc.stderr or ""))

            if proc.returncode != 0 or not produced_pdf.exists():
                sys.stderr.write((proc.stdout or "") + "\n" + (proc.stderr or ""))
                return 2

            target = run_root / "build" / stage / variant
            target.mkdir(parents=True, exist_ok=True)
            pdf = target / "paper.pdf"
            log = target / "paper.log"
            shutil.copyfile(produced_pdf, pdf)
            shutil.copyfile(produced_log, log)

            reports.append({
                "variant": variant,
                "exit_code": 0,
                "pdf": {"path": str(pdf.relative_to(run_root)), "sha256": sha(pdf), "locator": "complete PDF"},
                "log": {"path": str(log.relative_to(run_root)), "sha256": sha(log), "locator": "complete log"},
            })

    out = {
        "schema_version": job["schema_version"],
        "run_id": job["run_id"],
        "stage": job["stage"],
        "round": job["round"],
        "snapshot_sha256": job["snapshot_sha256"],
        "worktree_sha256": job["worktree_sha256"],
        "inputs": job["inputs"],
        "summary": "Local trusted build completed",
        "reports": reports,
    }
    dump(out)
    return 0


def run(job_path: Path, prompt_path: Path):
    del job_path, prompt_path
    sys.stderr.write("This local adapter has no enforceable sandbox; live execution is disabled.\n")
    return 2


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in {"check", "run"}:
        sys.stderr.write("Usage: pi_parley_local_launcher.py check JOB.json | run JOB.json PROMPT.md\n")
        return 2
    mode = sys.argv[1]
    job_path = Path(sys.argv[2]).resolve()
    if not job_path.exists():
        sys.stderr.write(f"Missing job file: {job_path}\n")
        return 2
    if mode == "check":
        return check(job_path)
    if len(sys.argv) < 4:
        sys.stderr.write("run requires prompt file path\n")
        return 2
    return run(job_path, Path(sys.argv[3]).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
