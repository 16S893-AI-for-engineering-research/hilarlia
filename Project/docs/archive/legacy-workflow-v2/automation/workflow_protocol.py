"""Versioned, dependency-free contracts for the paper workflow.

Schema validation proves shape/provenance, NOT scientific truth. Scientific
acceptance still needs independent review and the human release gate.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse

VERSION = 2
AGENT_STAGES = (
    "manuscript_map", "text_review", "cosmetics_review", "research_audit",
    "scout_direct", "scout_adjacent", "researcher", "selection", "development",
    "design_review", "numerical", "evaluator", "editorial_decision", "writer",
    "final_text", "final_cosmetics", "final_science", "verifier",
)
BUILD_STAGES = ("baseline_build", "final_build")
GATES = ("research_gate", "release_gate", "human_gate", "completed", "failed")
STAGES = BUILD_STAGES + AGENT_STAGES + GATES


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def json_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def inside(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError(f"Expected relative path: {relative!r}")
    parts = Path(relative).parts
    if ".." in parts:
        raise ValueError(f"Parent traversal forbidden: {relative}")
    path = root / relative
    for parent in (path, *path.parents):
        if parent == root:
            break
        if parent.is_symlink():
            raise ValueError(f"Symlink forbidden: {parent}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path escaped root: {relative}")
    return path


def text(obj: dict, key: str) -> str:
    if not isinstance(obj, dict):
        raise ValueError(f"Expected an object containing {key}")
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing nonempty string: {key}")
    return value


def array(obj: dict, key: str, minimum=0) -> list:
    if not isinstance(obj, dict):
        raise ValueError(f"Expected an object containing {key}")
    value = obj.get(key)
    if not isinstance(value, list) or len(value) < minimum:
        raise ValueError(f"Expected list {key} with at least {minimum} entries")
    return value


def strings(obj: dict, key: str, minimum=0) -> list[str]:
    values = array(obj, key, minimum)
    if any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"Expected nonempty strings in {key}")
    return values


def choice(obj: dict, key: str, options):
    value = text(obj, key)
    if value not in options:
        raise ValueError(f"{key} must be one of {options}, got {value!r}")
    return value


def ids(items: list, key="id") -> set[str]:
    values = [text(item, key) for item in items]
    if len(values) != len(set(values)) or any(not re.fullmatch(r"[A-Za-z0-9_-]+", x) for x in values):
        raise ValueError("IDs must be unique alphanumeric/hyphen/underscore strings")
    return set(values)


def refs(root: Path, values: list, allowed_prefixes=("source/", "research/", "artifacts/", "build/", "worktree/")):
    for ref in values:
        path = text(ref, "path")
        text(ref, "locator")
        if not path.startswith(allowed_prefixes):
            raise ValueError(f"Evidence outside approved areas: {path}")
        target = inside(root, path)
        if not target.is_file() or digest(target) != text(ref, "sha256"):
            raise ValueError(f"Missing or changed evidence: {path}")


def sources(items: list):
    ids(items)
    for source in items:
        for key in ("title", "authors", "venue_year", "locator", "support", "retrieved_at"):
            text(source, key)
        if urlparse(text(source, "url")).scheme not in {"https", "http"}:
            raise ValueError("Source URL must be HTTP(S)")
        if source.get("journal_version_checked") is not True:
            raise ValueError("Check for a journal version before using a source")


# Examples are also included in the agent prompt. Values are examples, not evidence.
REF = {"path": "source/Work-In-Progress/main.tex", "sha256": "ACTUAL_SHA256", "locator": "lines 1-10"}
SOURCE = {"id": "S1", "title": "Actual publication title", "authors": "Actual authors", "venue_year": "Venue/year or explicitly preprint", "url": "https://publisher.example/paper", "locator": "Theorem 2", "support": "What the source actually establishes; not a novelty assertion", "retrieved_at": "ISO-8601 date", "journal_version_checked": True}
FINDING = {"id": "F1", "kind": "editorial", "severity": "minor", "location": "section/line/page", "evidence": [REF], "recommendation": "Specific actionable edit; no new scientific claim"}
PROPOSAL = {"id": "R1P1", "kind": "extension", "target": "Current claim/section", "bottleneck": "Specific limitation", "technique_ids": ["D1"], "claim": "Precise testable candidate, not established fact", "new_step": "What is not supplied by existing work", "expected_benefit": "Measurable benefit over named baseline", "closest_prior_work": "Source IDs and exact difference; search limitations", "assumptions": ["Assumption"], "falsification_test": "Smallest disconfirming example/test", "needs_numerical": False, "origin": "New candidate, not existing active/commented text"}
EXAMPLES = {
    "manuscript_map": {"claims": [{"id": "C1", "claim": "Current claim", "location": "Theorem/lines", "assumptions": ["Assumption"], "dependencies": [], "status": "active"}], "bottlenecks": ["Open issue"], "commented_or_historical": ["Dormant idea and location"]},
    "text_review": {"findings": [FINDING]},
    "cosmetics_review": {"findings": [FINDING]},
    "research_audit": {"findings": [{**FINDING, "kind": "scientific", "severity": "major"}]},
    "scout_direct": {"search_log": [{"query": "Public topic query", "outcome": "Sources examined and limitations"}], "sources": [SOURCE], "techniques": [{"id": "D1", "name": "Technique", "source_ids": ["S1"], "success_evidence": "Actual guarantee or empirical comparison and setting", "target_bottleneck": "Map ID", "transfer_conditions": "Matching assumptions", "obstacles": "Quantum/noncommutative issues", "first_test": "Minimal test"}], "limitations": "Coverage and inaccessible sources"},
    "researcher": {"proposals": [PROPOSAL], "no_improvement_reason": "Use empty string if candidates exist"},
    "selection": {"decision": "SELECT", "selected_ids": ["R1P1"], "assessments": [{"id": "R1P1", "verdict": "SELECT", "reason": "Impact, feasibility, diversity, prior-work overlap and proposed falsification"}]},
    "development": {"results": [{"id": "R1P1", "status": "SUPPORTED", "claim": "Exact resulting statement", "assumptions": ["Assumption"], "evidence": [REF], "needs_numerical": False}], "experiment_plan": None},
    "design_review": {"decision": "APPROVE", "checks": ["Question, baselines, metrics, ranges, seeds, limiting cases and failure criteria reviewed"], "evidence": [REF]},
    "numerical": {"decision": "PASS", "commands": ["Exact approved command"], "environment": "Runtime/dependency versions", "checks": ["Independent limiting case, units, uncertainty, sensitivity"], "evidence": [REF]},
    "evaluator": {"decision": "ACCEPT", "assessments": [{"id": "R1P1", "verdict": "ACCEPT", "claim": "Exact approved claim", "assumptions": ["Assumption"], "evidence": [REF], "citations": [SOURCE], "checks": ["Independent proof/edge-case checks actually performed"], "delta_over_prior_work": "Precise improvement; correctness repair need not be novel", "novelty_search_limitations": "What has not been ruled out", "caveats": ["Limit"]}], "approved_assets": []},
    "editorial_decision": {"approved_edits": [{"finding_id": "text_review-r1:F1", "location": "Exact source location", "instruction": "Approved prose-only edit", "reason": "Preserves meaning"}], "deferred": ["Scientific/conflicting requests excluded"]},
    "writer": {"changed_files": ["Work-In-Progress/main.tex"], "applied_edit_ids": ["text_review-r1:F1"], "applied_claim_ids": [], "unresolved_claim_ids": [], "unresolved_edit_ids": [], "unresolved": []},
    "final_text": {"decision": "PASS", "checks": ["Actual revised prose checked"], "evidence": [REF], "blocking_findings": []},
    "final_cosmetics": {"decision": "PASS", "checks": ["Actual new PDF pages inspected"], "evidence": [REF], "blocking_findings": []},
    "final_science": {"decision": "PASS", "checks": ["Claims/diff, proofs, citations, numerical assets checked"], "evidence": [REF], "blocking_findings": []},
    "verifier": {"decision": "PASS", "checks": ["All final reviews, clean build, complete diff, citation resolution and highlight-disable build checked"], "evidence": [REF], "blocking_findings": []},
}
EXAMPLES["scout_adjacent"] = EXAMPLES["scout_direct"]


def validate_payload(stage: str, data: dict, root: Path):
    """Validate stage-local requirements; engine validates cross-stage relations."""
    text(data, "summary")
    if stage in ("text_review", "cosmetics_review", "research_audit"):
        findings = array(data, "findings")
        ids(findings)
        for finding in findings:
            kind_raw = text(finding, "kind").lower()
            severity_raw = text(finding, "severity").lower()
            if kind_raw not in ("editorial", "scientific"):
                if kind_raw in ("minor", "major", "blocking"):
                    severity_raw = kind_raw
                    kind_raw = "scientific"
                elif "edit" in kind_raw or "writing" in kind_raw:
                    kind_raw = "editorial"
                else:
                    kind_raw = "scientific"
            if severity_raw not in ("minor", "major", "blocking"):
                if severity_raw in ("editorial", "scientific"):
                    kind_raw = severity_raw
                    severity_raw = "major"
                elif "block" in severity_raw:
                    severity_raw = "blocking"
                elif "minor" in severity_raw:
                    severity_raw = "minor"
                else:
                    severity_raw = "major"
            finding["kind"] = kind_raw
            finding["severity"] = severity_raw
            for k in ("location", "recommendation"):
                text(finding, k)
            evidence = array(finding, "evidence")
            if evidence:
                refs(root, evidence)
    elif stage == "manuscript_map":
        claims = array(data, "claims", 1)
        ids(claims)
        for claim in claims:
            for k in ("claim", "location"):
                text(claim, k)
            strings(claim, "assumptions")
            strings(claim, "dependencies")
            raw_status = text(claim, "status").lower()
            normalized_status = re.split(r"[^a-z]+", raw_status, 1)[0]
            aliases = {"asserted": "unverified", "draft": "unverified", "tentative": "unverified", "inactive": "historical", "proved": "active", "follows": "active", "uncertain": "unverified", "partly": "unverified", "the": "unverified"}
            normalized_status = aliases.get(normalized_status, normalized_status)
            if normalized_status not in ("active", "commented", "historical", "unverified"):
                if "comment" in raw_status:
                    normalized_status = "commented"
                elif "histor" in raw_status:
                    normalized_status = "historical"
                elif any(tag in raw_status for tag in ("unverified", "uncertain", "unsupported", "asserted", "unknown")):
                    normalized_status = "unverified"
                else:
                    normalized_status = "active"
            claim["status"] = normalized_status
        strings(data, "bottlenecks")
        strings(data, "commented_or_historical")
    elif stage.startswith("scout_"):
        for entry in array(data, "search_log", 1):
            text(entry, "query")
            text(entry, "outcome")
        source_list = array(data, "sources")
        sources(source_list)
        source_ids = ids(source_list)
        techniques = array(data, "techniques")
        ids(techniques)
        for technique in techniques:
            for k in ("name", "success_evidence", "target_bottleneck", "transfer_conditions", "obstacles", "first_test"):
                text(technique, k)
            if not set(strings(technique, "source_ids", 1)) <= source_ids:
                raise ValueError("Technique references unknown source")
        text(data, "limitations")
    elif stage == "researcher":
        proposals = array(data, "proposals")
        ids(proposals)
        if len(proposals) > 6:
            raise ValueError("At most six distinct candidates")
        if not proposals:
            text(data, "no_improvement_reason")
        for proposal in proposals:
            raw_kind = text(proposal, "kind").lower()
            aliases = {"limitation": "correction", "counterexample": "correction", "bugfix": "correction", "repair": "correction", "new": "extension", "novel": "extension"}
            kind = aliases.get(raw_kind, raw_kind)
            if kind not in ("correction", "extension"):
                kind = "extension"
            proposal["kind"] = kind
            for k in ("target", "bottleneck", "claim", "new_step", "expected_benefit", "closest_prior_work", "falsification_test", "origin"):
                text(proposal, k)
            strings(proposal, "assumptions")
            strings(proposal, "technique_ids")
            if type(proposal.get("needs_numerical")) is not bool:
                raise ValueError("needs_numerical must be boolean")
    elif stage == "selection":
        choice(data, "decision", ("SELECT", "RETRY", "NONE"))
        strings(data, "selected_ids")
        assessments = array(data, "assessments")
        ids(assessments)
        for item in assessments:
            choice(item, "verdict", ("SELECT", "REJECT"))
            text(item, "reason")
    elif stage == "development":
        results = array(data, "results", 1)
        ids(results)
        for result in results:
            choice(result, "status", ("SUPPORTED", "UNRESOLVED"))
            text(result, "claim")
            strings(result, "assumptions")
            refs(root, array(result, "evidence", 1))
            if type(result.get("needs_numerical")) is not bool:
                raise ValueError("needs_numerical must be boolean")
        if any(r["needs_numerical"] for r in results):
            plan = data.get("experiment_plan")
            if not isinstance(plan, dict):
                raise ValueError("Numerical claims require a preregistered experiment_plan")
            for k in ("question", "model", "baselines", "metrics", "parameter_ranges", "seeds", "uncertainty", "failure_criteria", "limiting_cases"):
                text(plan, k)
    elif stage in ("design_review", "numerical"):
        choice(data, "decision", ("APPROVE", "REJECT") if stage == "design_review" else ("PASS", "FAIL"))
        strings(data, "checks", 1)
        refs(root, array(data, "evidence", 1))
        if stage == "numerical":
            strings(data, "commands", 1)
            text(data, "environment")
    elif stage == "evaluator":
        choice(data, "decision", ("ACCEPT", "RETRY", "NONE"))
        assessments = array(data, "assessments", 1)
        ids(assessments)
        for item in assessments:
            choice(item, "verdict", ("ACCEPT", "REJECT"))
            for k in ("claim", "delta_over_prior_work", "novelty_search_limitations"):
                text(item, k)
            strings(item, "assumptions")
            strings(item, "checks", 1)
            strings(item, "caveats")
            refs(root, array(item, "evidence", 1))
            sources(array(item, "citations"))
        for asset in array(data, "approved_assets"):
            text(asset, "claim_id")
            refs(root, [asset])
            destination = text(asset, "destination")
            if not destination.startswith("Work-In-Progress/Figures/"):
                raise ValueError("Approved assets must target Figures/")
            inside(root, destination)
            if not asset["path"].startswith("research/numerical-"):
                raise ValueError("Approved assets must come from a numerical stage")
    elif stage == "editorial_decision":
        for item in array(data, "approved_edits"):
            for k in ("finding_id", "location", "instruction", "reason"):
                text(item, k)
        strings(data, "deferred")
    elif stage == "writer":
        for k in ("changed_files", "applied_edit_ids", "applied_claim_ids", "unresolved_claim_ids", "unresolved_edit_ids", "unresolved"):
            strings(data, k)
    elif stage.startswith("final_") or stage == "verifier":
        choice(data, "decision", ("PASS", "FAIL"))
        strings(data, "checks", 1)
        refs(root, array(data, "evidence", 1))
        strings(data, "blocking_findings")
        if data["decision"] == "PASS" and data["blocking_findings"]:
            raise ValueError("PASS contradicts blocking findings")
    else:
        raise ValueError(f"Unknown agent stage: {stage}")
