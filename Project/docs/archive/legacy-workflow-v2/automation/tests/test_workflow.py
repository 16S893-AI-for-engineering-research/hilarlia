"""Offline orchestration tests. All papers, proofs, PDFs and agents here are synthetic.
No fixture constitutes scientific validation or a sandbox implementation.
"""
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

AUTOMATION = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AUTOMATION))
from workflow_engine import (Engine, capture, init_run, json_hash, parse_agent_stream,
                             read_json, run_lock, save_json, validate_config)
from workflow_protocol import EXAMPLES, digest, inside, validate_payload
from workflow_runner import cost_rows, main
from workflow_prompts import make_prompt


def reference(directory, relative):
    return {"path": relative, "sha256": digest(directory / relative), "locator": "Synthetic test fixture"}


def payload(engine):
    job = engine.job()
    stage = engine.stage
    result = {k: job[k] for k in ("schema_version", "run_id", "stage", "round", "snapshot_sha256", "worktree_sha256", "inputs")}
    result["summary"] = "SYNTHETIC TEST OUTPUT, not scientific evidence"
    if stage in ("baseline_build", "final_build"):
        reports = []
        for variant in job["build_variants"]:
            parent = engine.directory / "build" / stage / variant
            parent.mkdir(parents=True, exist_ok=True)
            (parent / "paper.pdf").write_bytes(b"%PDF-1.4\nSYNTHETIC TEST ONLY\n")
            (parent / "paper.log").write_text("Synthetic mock build log, no LaTeX execution.\n")
            reports.append({"variant": variant, "exit_code": 0,
                            "pdf": reference(engine.directory, str((parent / "paper.pdf").relative_to(engine.directory))),
                            "log": reference(engine.directory, str((parent / "paper.log").relative_to(engine.directory)))})
        result["reports"] = reports
        return result
    body = copy.deepcopy(EXAMPLES[stage])
    source = "source/" + engine.config["main_tex"]

    def replace_refs(value):
        if isinstance(value, dict):
            if "sha256" in value and "locator" in value:
                return reference(engine.directory, source)
            return {k: replace_refs(v) for k, v in value.items()}
        if isinstance(value, list):
            return [replace_refs(v) for v in value]
        return value

    body = replace_refs(body)
    if stage == "scout_adjacent":
        body["techniques"][0]["id"] = "A1"
    if stage == "development":
        body["results"] = [{"id": i, "status": "SUPPORTED", "claim": "Synthetic exact result", "assumptions": ["Synthetic assumption"], "evidence": [reference(engine.directory, source)], "needs_numerical": False} for i in engine.state["selected_ids"]]
    if stage == "evaluator":
        body["assessments"] = []
        for r in engine.latest("development")["results"]:
            a = copy.deepcopy(EXAMPLES["evaluator"]["assessments"][0])
            a.update({"id": r["id"], "claim": r["claim"], "assumptions": r["assumptions"], "evidence": r["evidence"]})
            body["assessments"].append(a)
    if stage == "writer":
        bundle = engine.latest("approved_bundle")
        edits = [x["finding_id"] for x in bundle["editorial_edits"]]
        claims = [x["id"] for x in bundle["claims"]]
        body.update(changed_files=[engine.config["main_tex"]] if edits or claims else [],
                    applied_edit_ids=edits, applied_claim_ids=claims,
                    unresolved_claim_ids=[], unresolved_edit_ids=[], unresolved=[])
    if stage in ("final_text", "final_science"):
        body["evidence"] = [reference(engine.directory, "worktree/" + engine.config["main_tex"])]
    if stage == "final_cosmetics":
        body["evidence"] = [engine.latest("final_build")["reports"][0]["pdf"]]
    result.update(body)
    return result


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = read_json(AUTOMATION / "workflow.config.json")
        self.config["research_objective"] = "SYNTHETIC offline test"
        for relative in self.config["writer_files"]:
            p = self.root / relative
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("% Synthetic fixture\n")
        (self.root / self.config["main_tex"]).write_text(
            "% Preamble unchanged\n\\begin{document}\n\\begin{abstract}Baseline abstract.\\end{abstract}\n"
            "\\section{Body}\nBaseline paragraph.\n\\section{Notation}Existing notation.\n\\section{Proof}Proof.\n\\end{document}\n")
        (self.root / "skills").mkdir()
        (self.root / "skills/skills-paper_writing.md").write_text("Synthetic writing rules")
        (self.root / "WINS-LatexInclusion").mkdir()
        (self.root / "WINS-LatexInclusion/notation.tex").write_text("% Mock notation")
        self.config_path = self.root / "config.json"

    def tearDown(self):
        self.temp.cleanup()

    def create(self, run_id="test"):
        save_json(self.config_path, self.config)
        self.e = init_run(self.root, self.config_path, run_id)
        return self.e

    def step(self, changes=None):
        self.e.emit()
        job = self.e.job()
        data = payload(self.e)
        if self.e.stage == "writer" and data["changed_files"]:
            path = self.e.directory / "worktree" / self.e.config["main_tex"]
            path.write_text(path.read_text().replace("Baseline paragraph.", "\\\\writerrevision{Synthetic revised paragraph.}"))
        if changes:
            data.update(changes)
        self.e.record(data, job)
        return data

    def until(self, stage):
        for _ in range(60):
            if self.e.stage == stage:
                return
            self.step()
        self.fail(f"Never reached {stage}")

    def select(self):
        self.until("research_gate")
        self.e.approve_research(["R1P1"], "test-human", "Synthetic approval")

    def test_full_research_path_release_exact_snapshot(self):
        e = self.create()
        live = (self.root / self.config["main_tex"]).read_text()
        self.select()
        self.until("writer")
        self.assertEqual(e.job()["inputs"].keys(), {"approved_bundle-r1"})
        self.assertNotIn("artifacts", e.job()["permissions"]["read_only"])
        self.assertNotIn("research", e.job()["permissions"]["read_only"])
        self.assertEqual(len(e.latest("approved_bundle")["claims"]), 1)
        self.until("release_gate")
        self.assertFalse((self.root / "AI-Versions").exists())
        verified = e.state["verified_worktree_sha256"]
        expected_paper = (e.directory / "worktree" / self.config["main_tex"]).read_text()
        self.assertNotEqual(expected_paper, live)
        # Changes to live project after init must NEVER be archived as approved work.
        (self.root / self.config["main_tex"]).write_text("Unreviewed live edit")
        version = e.release("test-human", "Reviewed synthetic artifacts", verified)
        self.assertEqual(e.stage, "completed")
        self.assertEqual((version / self.config["main_tex"]).read_text(), expected_paper)
        self.assertEqual((self.root / self.config["main_tex"]).read_text(), "Unreviewed live edit")
        self.assertTrue((version / "WINS-LatexInclusion/notation.tex").exists())
        e.assert_current()  # All relative evidence paths still resolve after archival.
        with self.assertRaises(ValueError):
            self.create()

    def test_disabled_research_still_writes_and_reviews(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("release_gate")
        self.assertFalse(any(k.startswith("researcher-") for k in e.state["artifacts"]))
        self.assertEqual(e.latest("approved_bundle")["claims"], [])
        self.assertIsNotNone(e.latest("final_science"))

    def test_no_improvement_is_valid_not_forced_novelty(self):
        e = self.create()
        self.until("researcher")
        self.step({"proposals": [], "no_improvement_reason": "No grounded candidate found"})
        self.step({"decision": "NONE", "selected_ids": [], "assessments": []})
        self.assertEqual(e.stage, "editorial_decision")
        self.until("release_gate")
        self.assertEqual(e.latest("approved_bundle")["claims"], [])

    def test_exploration_retry_cap_preserves_history(self):
        e = self.create()
        for round_ in (1, 2):
            self.until("selection")
            self.step({"decision": "RETRY", "selected_ids": [], "assessments": [{"id": "R1P1", "verdict": "REJECT", "reason": "Needs distinct idea"}]})
        self.assertEqual(e.stage, "editorial_decision")
        self.assertIn("researcher-r1", e.state["artifacts"])
        self.assertIn("researcher-r2", e.state["artifacts"])

    def test_development_retry_cap_excludes_rejected_claims(self):
        e = self.create()
        self.select()
        for _ in range(2):
            self.until("evaluator")
            data = payload(e)
            data["decision"] = "RETRY"
            data["assessments"][0]["verdict"] = "REJECT"
            self.e.record(data, e.job())
        self.assertEqual(e.stage, "editorial_decision")
        self.step()
        self.assertEqual(e.latest("approved_bundle")["claims"], [])

    def test_human_shortlist_and_skip(self):
        e = self.create()
        self.until("research_gate")
        with self.assertRaises(ValueError):
            e.approve_research(["invented"], "human", "reason")
        with self.assertRaises(ValueError):
            e.execute()
        e.approve_research([], "human", "Skip expensive branch", skip=True)
        self.assertEqual(e.stage, "editorial_decision")
        self.assertEqual(e.state["selected_ids"], [])

    def test_numerical_design_gate_and_accepted_assets(self):
        e = self.create()
        self.select()
        data = payload(e)
        data["results"][0]["needs_numerical"] = True
        data["experiment_plan"] = {k: "Synthetic preregistration" for k in ("question", "model", "baselines", "metrics", "parameter_ranges", "seeds", "uncertainty", "failure_criteria", "limiting_cases")}
        e.record(data, e.job())
        self.assertEqual(e.stage, "design_review")
        self.step()
        self.assertEqual(e.stage, "numerical")
        e.emit()
        artifact = e.directory / "research/numerical-r1/result.csv"
        artifact.write_text("synthetic_value\n1\n")
        self.step()
        data = payload(e)
        data["approved_assets"] = [{**reference(e.directory, "research/numerical-r1/result.csv"), "claim_id": "R1P1", "destination": "Work-In-Progress/Figures/results.csv"}]
        e.record(data, e.job())
        self.step()
        self.assertEqual((e.directory / "worktree/Work-In-Progress/Figures/results.csv").read_bytes(), artifact.read_bytes())
        self.until("release_gate")

    def test_design_rejection_blocks_experiment_can_skip_research(self):
        e = self.create()
        self.select()
        data = payload(e)
        data["results"][0]["needs_numerical"] = True
        data["experiment_plan"] = {k: "Synthetic plan" for k in ("question", "model", "baselines", "metrics", "parameter_ranges", "seeds", "uncertainty", "failure_criteria", "limiting_cases")}
        e.record(data, e.job())
        self.step({"decision": "REJECT"})
        self.assertEqual(e.stage, "human_gate")
        self.assertIsNone(e.latest("numerical"))
        e.approve_research([], "human", "Proceed editorial only", skip=True)
        self.assertEqual(e.stage, "editorial_decision")

    def test_negative_final_review_cannot_release_or_skip(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("final_science")
        self.step({"decision": "FAIL", "blocking_findings": ["Synthetic proof failure"]})
        self.assertEqual(e.stage, "human_gate")
        with self.assertRaises(ValueError):
            e.release("human", "override", json_hash(e.state["worktree_manifest"]))
        with self.assertRaises(ValueError):
            e.approve_research([], "human", "skip failure", skip=True)

    def test_missing_and_conflicting_verdicts_fail(self):
        e = self.create()
        self.until("selection")
        data = payload(e)
        del data["decision"]
        with self.assertRaises(ValueError):
            e.record(data, e.job())
        data = payload(e)
        data["decision"] = "NONE"
        with self.assertRaises(ValueError):
            e.record(data, e.job())
        self.assertEqual(e.stage, "selection")

    def test_stale_handoff_and_snapshot_rejected(self):
        e = self.create()
        self.until("researcher")
        self.assertIn("text_review-r1", e.job()["inputs"])
        self.assertIn("research_audit-r1", e.job()["inputs"])
        data = payload(e)
        data["inputs"] = {}
        with self.assertRaises(ValueError):
            e.record(data, e.job())
        data = payload(e)
        data["snapshot_sha256"] = "old"
        with self.assertRaises(ValueError):
            e.record(data, e.job())

    def test_prior_evidence_tampering_detected(self):
        e = self.create()
        self.step()
        (e.directory / "build/baseline_build/normal/paper.pdf").write_bytes(b"%PDF-changed")
        with self.assertRaises(ValueError):
            e.emit()

    def test_frozen_config_and_source(self):
        e = self.create()
        self.config["enable_research"] = False
        save_json(self.config_path, self.config)
        self.assertTrue(e.config["enable_research"])
        source = e.directory / "source" / self.config["main_tex"]
        source.write_text("changed")
        with self.assertRaises(ValueError):
            e.emit()

    def test_writer_scope_and_actual_diff(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("writer")
        e.emit()
        job = e.job()
        main_file = e.directory / "worktree" / self.config["main_tex"]
        main_file.write_text(main_file.read_text().replace("Baseline paragraph.", "\\writerrevision{Clearer paragraph.}"))
        data = payload(e)
        data["changed_files"] = [self.config["main_tex"]]
        e.record(data, job)
        self.assertEqual(e.stage, "final_build")
        self.assertIn("Clearer paragraph", (e.directory / "artifacts/manuscript.patch").read_text())
        self.assertNotEqual(e.job()["worktree_sha256"], e.state["snapshot_sha256"])
        self.until("release_gate")

    def test_preabstract_and_notation_are_protected(self):
        for index, (old, new) in enumerate((("Preamble unchanged", "Preamble changed"), ("Existing notation.", "Removed."))):
            with self.subTest(old=old):
                e = self.create("case" + str(index))
                self.config["enable_research"] = False
                self.until("research_gate") if e.config["enable_research"] else None
                if e.stage == "research_gate":
                    e.approve_research([], "human", "skip", True)
                self.until("writer")
                p = e.directory / "worktree" / self.config["main_tex"]
                p.write_text(p.read_text().replace(old, new))
                with self.assertRaises(ValueError):
                    e.scope_check()

    def test_unapproved_claim_in_writer_is_rejected(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("writer")
        with self.assertRaises(ValueError):
            self.step({"applied_claim_ids": ["unapproved"]})

    def test_editorial_cannot_approve_scientific_finding(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("text_review")
        data = payload(e)
        data["findings"][0]["kind"] = "scientific"
        e.record(data, e.job())
        self.until("editorial_decision")
        with self.assertRaises(ValueError):
            self.step()

    def test_build_errors_and_missing_disabled_variant(self):
        e = self.create()
        data = payload(e)
        log = e.directory / data["reports"][0]["log"]["path"]
        log.write_text("! Fatal error occurred")
        data["reports"][0]["log"] = reference(e.directory, str(log.relative_to(e.directory)))
        with self.assertRaises(ValueError):
            e.record(data, e.job())
        self.select()
        self.until("final_build")
        data = payload(e)
        final_log = e.directory / data["reports"][0]["log"]["path"]
        final_log.write_text("LaTeX Warning: There were undefined references.")
        data["reports"][0]["log"] = reference(e.directory, str(final_log.relative_to(e.directory)))
        with self.assertRaises(ValueError):
            e.record(data, e.job())
        data = payload(e)
        data["reports"] = data["reports"][:1]
        with self.assertRaises(ValueError):
            e.record(data, e.job())

    def test_final_cosmetics_cannot_cite_old_pdf(self):
        e = self.create()
        self.select()
        self.until("final_cosmetics")
        data = payload(e)
        data["evidence"] = [e.latest("baseline_build")["reports"][0]["pdf"]]
        with self.assertRaises(ValueError):
            e.record(data, e.job())

    def test_release_hash_and_worktree_tamper(self):
        e = self.create()
        self.select()
        self.until("release_gate")
        with self.assertRaises(ValueError):
            e.release("human", "reason", "wrong hash")
        (e.directory / "worktree" / self.config["main_tex"]).write_text("tampered")
        with self.assertRaises(ValueError):
            e.release("human", "reason", e.state["verified_worktree_sha256"])

    def test_default_launcher_blocks_no_paid_calls(self):
        e = self.create()
        with self.assertRaisesRegex(ValueError, "Live execution blocked"):
            e.execute()
        self.assertEqual(e.stage, "baseline_build")

    def test_legacy_inspection_but_no_execution(self):
        e = self.create()
        del e.state["schema_version"]
        e.save()
        main(["status", "--run-id", "test"], root=self.root)
        with self.assertRaises(SystemExit):
            main(["run", "--run-id", "test"], root=self.root)

    def test_hidden_symlink_inside_snapshot_is_ignored(self):
        hidden = self.root / "Work-In-Progress/.venv"
        hidden.mkdir(parents=True, exist_ok=True)
        (hidden / "bin").mkdir(parents=True, exist_ok=True)
        (hidden / "bin/python").symlink_to(self.root / self.config["main_tex"])
        e = self.create("hidden-symlink")
        self.assertEqual(e.stage, "baseline_build")

    def test_path_traversal_symlinks_and_duplicate_ids(self):
        with self.assertRaises(ValueError):
            self.create("../escape")
        with self.assertRaises(ValueError):
            inside(self.root, "../escape")
        (self.root / "skills/outside").symlink_to(self.root / self.config["main_tex"])
        with self.assertRaises(ValueError):
            self.create()

    def test_usage_aggregates_all_turns_and_rejects_stale_final(self):
        path = self.root / "events.jsonl"
        def event(text_, stop="stop", cost=0.2):
            return {"type": "message_end", "message": {"role": "assistant", "model": "mock", "stopReason": stop,
                    "content": [{"type": "text", "text": text_}], "usage": {"totalTokens": 10, "cost": {"total": cost}}}}
        path.write_text("\n".join(json.dumps(e) for e in [event("Intermediate", "toolUse"), event('{"ok":true}'), {"type": "agent_settled"}]))
        result, usage, error = parse_agent_stream(path, 10000)
        self.assertIsNone(error)
        self.assertEqual(result, {"ok": True})
        self.assertEqual(usage["cost_usd"], 0.4)
        self.assertEqual(usage["assistant_turns"], 2)
        with path.open("a") as f:
            f.write("\n" + json.dumps(event("", "error")))
        result, usage, error = parse_agent_stream(path, 10000)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertAlmostEqual(usage["cost_usd"], 0.6)

    def test_recover_last_valid_json_object_after_malformed_prefix(self):
        path = self.root / "recover.jsonl"
        text = '{"broken": true,,}\nCorrection follows.\n{"ok": true, "n": 1}'
        msg = {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "content": [{"type": "text", "text": text}], "usage": {"totalTokens": 1, "cost": {"total": 0.1}}}}
        path.write_text(json.dumps(msg) + "\n" + '{"type":"agent_settled"}\n')
        result, _, error = parse_agent_stream(path, 10000)
        self.assertIsNone(error)
        self.assertEqual(result, {"ok": True, "n": 1})

    def test_stream_requires_settled_and_preserves_unicode_line_separators(self):
        path = self.root / "unicode.jsonl"
        msg = {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "content": [{"type": "text", "text": json.dumps({"text": "a\u2028b"}, ensure_ascii=False)}], "usage": {"totalTokens": 1, "cost": {"total": 0.1}}}}
        path.write_text(json.dumps(msg, ensure_ascii=False) + "\n")
        self.assertIsNotNone(parse_agent_stream(path, 10000)[2])
        with path.open("a") as f:
            f.write('{"type":"agent_settled"}\n')
        result, _, error = parse_agent_stream(path, 10000)
        self.assertIsNone(error)
        self.assertEqual(result["text"], "a\u2028b")

    def test_successful_agent_subprocess_records_only_final_artifact(self):
        e = self.create()
        self.step()
        answer = payload(e)
        script = self.root / "synthetic-agent.py"
        script.write_text("import json\nprint(json.dumps(" + repr({"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "model": "mock", "content": [{"type": "text", "text": json.dumps(answer)}], "usage": {"totalTokens": 2, "cost": {"total": 0.15}}}}) + "))\nprint('{\"type\":\"agent_settled\"}')\n")
        with patch.object(e, "runtime_check", return_value=[sys.executable, str(script)]):
            e.execute()
        self.assertEqual(e.stage, "text_review")
        self.assertAlmostEqual(e.state["costs"]["total_usd"], 0.15)
        self.assertNotIn("message_end", json.dumps(e.latest("manuscript_map")))

    def test_unknown_cost_is_not_zero_success(self):
        path = self.root / "events.jsonl"
        path.write_text(json.dumps({"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "content": [{"type": "text", "text": "{}"}]}}))
        _, usage, _ = parse_agent_stream(path, 1000)
        self.assertFalse(usage["complete"])

    def test_output_timeout_and_tool_limits(self):
        cases = [
            ("import time; time.sleep(5)", 1, 10000, 10, "timeout"),
            ("print('x'*10000)", 5, 100, 10, "byte budget"),
            ("print('{\"type\":\"tool_execution_start\"}')", 5, 10000, 0, "tool-call"),
            ("raise SystemExit(7)", 5, 10000, 10, "exited 7"),
        ]
        for code, timeout, size, tools, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                capture([sys.executable, "-c", code], self.root, self.root / "out", self.root / "err", timeout, size, tools)

    def test_evaluator_prompt_binds_scratch_checks(self):
        e = self.create()
        self.select()
        self.until("evaluator")
        prompt = make_prompt(e.job())
        self.assertIn("max 1000 enumerated candidates", prompt)
        self.assertIn("60 seconds of", prompt)
        self.assertIn("uncapped Cartesian product", prompt)
        self.assertIn("scratch script from a prior failed", prompt)
        self.assertEqual(e.job()["permissions"]["tool_mapping"]["web_search"], "bash")
        self.assertEqual(e.job()["permissions"]["tool_mapping"]["restricted_python"], "bash")

    def test_check_budget_defaults_are_validated_and_capped(self):
        config = copy.deepcopy(self.config)
        config["limits"].pop("max_check_operators", None)
        config["limits"].pop("max_check_seconds", None)
        validate_config(config)
        self.assertEqual(config["limits"]["max_check_operators"], 1000)
        self.assertEqual(config["limits"]["max_check_seconds"], 60)
        for key, invalid in (("max_check_operators", 1001), ("max_check_seconds", 61)):
            bad = copy.deepcopy(config)
            bad["limits"][key] = invalid
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Check limits"):
                validate_config(bad)

    def test_nono_parley_model_limit_is_clamped_in_disposable_extension_copy(self):
        from importlib.util import spec_from_file_location, module_from_spec
        path = AUTOMATION / "launchers/pi_nono_workflow_launcher.py"
        spec = spec_from_file_location("nono_limit_test", path)
        launcher = module_from_spec(spec)
        spec.loader.exec_module(launcher)
        original = self.root / "parley-extension"
        (original / "dist").mkdir(parents=True)
        source_models = original / "dist/models.js"
        source_models.write_text("export const model = { maxTokens: options.maxTokens, };\n")
        target = self.root / "sandbox" / "pi-agent" / "extension"
        staged = launcher.stage_bounded_extension(original, target, 8000)
        self.assertIn("Math.min(options.maxTokens", (staged / "dist/models.js").read_text())
        self.assertEqual(source_models.read_text(), "export const model = { maxTokens: options.maxTokens, };\n")

    def test_nono_profile_network_allows_public_web_but_denies_private_hosts(self):
        from importlib.util import spec_from_file_location, module_from_spec
        path = AUTOMATION / "launchers/pi_nono_workflow_launcher.py"
        spec = spec_from_file_location("nono_workflow_test", path)
        launcher = module_from_spec(spec)
        spec.loader.exec_module(launcher)
        source = {"network": {"credentials": ["parley"], "custom_credentials": {
            "parley": {"upstream": "https://parley.api.mit.edu", "endpoint_rules": [
                {"method": "POST", "path": "/v1/chat/completions"},
                {"method": "POST", "path": "/v1/responses"}]}}}}
        network = launcher.profile_network(source, public_web=True)
        self.assertIn("*.com", network["allow_domain"])
        self.assertIn("*.edu", network["allow_domain"])
        self.assertNotIn("*", network["allow_domain"])
        self.assertIn("127.*.*.*", network["deny_domain"])
        self.assertIn("10.*.*.*", network["deny_domain"])
        self.assertIn("169.254.*.*", network["deny_domain"])
        self.assertEqual(network["credentials"], ["parley"])
        self.assertEqual(network["custom_credentials"]["parley"]["endpoint_rules"], source["network"]["custom_credentials"]["parley"]["endpoint_rules"])

    def test_nono_workspace_rejects_input_changes_and_imports_only_declared_output(self):
        from importlib.util import spec_from_file_location, module_from_spec
        path = AUTOMATION / "launchers/pi_nono_workflow_launcher.py"
        spec = spec_from_file_location("nono_workspace_test", path)
        launcher = module_from_spec(spec)
        spec.loader.exec_module(launcher)
        run_root = self.root / "run"
        (run_root / "source").mkdir(parents=True)
        (run_root / "source/main.tex").write_text("trusted source")
        (run_root / "research/test").mkdir(parents=True)
        job = {"permissions": {"read_only": ["source"], "write": ["research/test"]}}
        job_path = run_root / "job.json"
        prompt_path = run_root / "prompt.md"
        job_path.write_text("{}")
        prompt_path.write_text("prompt")
        scratch, _, workspace = launcher._workspace(run_root, job, job_path, prompt_path)
        try:
            before = launcher.digest_tree(workspace)
            (workspace / "source/main.tex").write_text("tampered")
            (workspace / "research/test/result.md").write_text("result")
            with self.assertRaisesRegex(ValueError, "modified a non-writable job input"):
                launcher._import_outputs(workspace, run_root, job, before)
            self.assertFalse((run_root / "research/test/result.md").exists())
        finally:
            scratch.cleanup()

        scratch, _, workspace = launcher._workspace(run_root, job, job_path, prompt_path)
        try:
            before = launcher.digest_tree(workspace)
            (workspace / "research/test/result.md").write_text("verified output")
            launcher._import_outputs(workspace, run_root, job, before)
            self.assertEqual((run_root / "research/test/result.md").read_text(), "verified output")
        finally:
            scratch.cleanup()

        # final_build intentionally appends a macro override to this disposable
        # workspace file for the highlight-disabled variant. It must remain
        # scratch-only rather than being rejected as an input mutation.
        (run_root / "worktree/Work-In-Progress/LatexInclusion").mkdir(parents=True)
        defs_rel = "worktree/Work-In-Progress/LatexInclusion/Local-Definitions.tex"
        (run_root / defs_rel).write_text("trusted definitions")
        build_job = {"stage": "final_build", "main_tex": "worktree/Work-In-Progress/main.tex",
                     "permissions": {"read_only": ["worktree"], "write": ["build/final_build"]}}
        scratch, _, workspace = launcher._workspace(run_root, build_job, job_path, prompt_path)
        try:
            before = launcher.digest_tree(workspace)
            (workspace / defs_rel).write_text("trusted definitions\n% disposable override\n")
            prior_output = run_root / "build/final_build/normal/paper.log"
            prior_output.parent.mkdir(parents=True)
            prior_output.write_text("failed prior attempt")
            retry_output = workspace / "build/final_build/normal/paper.log"
            retry_output.parent.mkdir(parents=True, exist_ok=True)
            retry_output.write_text("successful retry")
            launcher._import_outputs(workspace, run_root, build_job, before)
            self.assertEqual((run_root / defs_rel).read_text(), "trusted definitions")
            self.assertEqual(prior_output.read_text(), "successful retry")
        finally:
            scratch.cleanup()

        # Agent-stage retries should also be able to overwrite files under a
        # declared output directory (e.g., research/evaluator-r1/*).
        eval_job = {"stage": "evaluator", "permissions": {"read_only": ["source"], "write": ["research/evaluator-r1"]}}
        (run_root / "research/evaluator-r1").mkdir(parents=True, exist_ok=True)
        (run_root / "research/evaluator-r1/evaluation.md").write_text("old attempt")
        scratch, _, workspace = launcher._workspace(run_root, eval_job, job_path, prompt_path)
        try:
            before = launcher.digest_tree(workspace)
            (workspace / "research/evaluator-r1/evaluation.md").write_text("new attempt")
            launcher._import_outputs(workspace, run_root, eval_job, before)
            self.assertEqual((run_root / "research/evaluator-r1/evaluation.md").read_text(), "new attempt")
        finally:
            scratch.cleanup()

        # Writer retries should be able to overwrite exact-file outputs.
        writer_job = {"stage": "writer", "permissions": {"read_only": ["source"],
                      "write": ["worktree/Work-In-Progress/QCPwQMDPs.tex"]}}
        (run_root / "worktree/Work-In-Progress").mkdir(parents=True, exist_ok=True)
        (run_root / "worktree/Work-In-Progress/QCPwQMDPs.tex").write_text("old draft")
        scratch, _, workspace = launcher._workspace(run_root, writer_job, job_path, prompt_path)
        try:
            before = launcher.digest_tree(workspace)
            (workspace / "worktree/Work-In-Progress/QCPwQMDPs.tex").write_text("new draft")
            launcher._import_outputs(workspace, run_root, writer_job, before)
            self.assertEqual((run_root / "worktree/Work-In-Progress/QCPwQMDPs.tex").read_text(), "new draft")
        finally:
            scratch.cleanup()

    def test_nono_build_prunes_redundant_local_temp_bib_entries(self):
        from importlib.util import spec_from_file_location, module_from_spec
        path = AUTOMATION / "launchers/pi_nono_workflow_launcher.py"
        spec = spec_from_file_location("nono_bib_prune_test", path)
        launcher = module_from_spec(spec)
        spec.loader.exec_module(launcher)
        cwd = self.root / "worktree/Work-In-Progress"
        (cwd / "LatexInclusion").mkdir(parents=True)
        (cwd.parent / "WINS-LatexInclusion/Bibliography").mkdir(parents=True)
        (cwd / "QCPwQMDPs.tex").write_text(
            "\\bibliography{../WINS-LatexInclusion/Bibliography/WINS-Quantum,./LatexInclusion/Local-Temp}"
        )
        (cwd.parent / "WINS-LatexInclusion/Bibliography/WINS-Quantum.bib").write_text(
            "@article{SharedKey, title={shared}}\n"
        )
        local = cwd / "LatexInclusion/Local-Temp.bib"
        local.write_text(
            "@article{SharedKey, title={duplicate}}\n\n@article{OnlyLocal, title={keep}}\n"
        )
        launcher._prune_redundant_local_temp_bib_entries(cwd, "QCPwQMDPs.tex")
        body = local.read_text()
        self.assertNotIn("SharedKey", body)
        self.assertIn("OnlyLocal", body)

    def test_local_launcher_does_not_fake_sandbox_preflight(self):
        launcher_path = AUTOMATION / "launchers/pi_parley_local_launcher.py"
        spec = importlib.util.spec_from_file_location("local_launcher_test", launcher_path)
        launcher = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launcher)
        job_path = self.root / "job.json"
        job_path.write_text(json.dumps({"stage": "evaluator", "permissions": {"tools": ["restricted_python"]}}))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = launcher.check(job_path)
        report = json.loads(output.getvalue())
        self.assertNotEqual(code, 0)
        for key in ("whole_process_isolation", "tool_budgets", "check_budgets_verified", "model_verified", "tools_verified"):
            self.assertIs(report[key], False)
        self.assertIsNone(report["effective_model"])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertNotEqual(launcher.run(job_path, self.root / "prompt.md"), 0)

    def test_runtime_rejects_the_unenforced_local_launcher(self):
        launcher = AUTOMATION / "launchers/pi_parley_local_launcher.py"
        self.config["data_sharing_approved"] = True
        self.config["launcher_argv"] = [str(launcher)]
        self.config["launcher_sha256"] = digest(launcher)
        e = self.create()
        job, _ = e.emit()
        with self.assertRaisesRegex(ValueError, "did not verify whole_process_isolation"):
            e.runtime_check(job)
        self.assertEqual(e.stage, "baseline_build")

    def test_local_launcher_streams_output_before_child_exit(self):
        launcher_path = AUTOMATION / "launchers/pi_parley_local_launcher.py"
        runner = self.root / "stream_test.py"
        runner.write_text(
            "import importlib.util,sys; from pathlib import Path; "
            f"spec=importlib.util.spec_from_file_location('launcher',{str(launcher_path)!r}); "
            "m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); "
            f"raise SystemExit(m.stream([sys.executable,'-c',\"import time; print('stream-ready',flush=True); time.sleep(1)\"],Path({str(self.root)!r})))"
        )
        process = subprocess.Popen([sys.executable, str(runner)], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
        try:
            self.assertEqual(process.stdout.readline().strip(), "stream-ready")
            self.assertIsNone(process.poll(), "Child should still be running when its output is observed")
        finally:
            process.kill()
            process.wait(timeout=5)
            process.stdout.close()
            process.stderr.close()

    def test_retry_prompt_includes_previous_failure_diagnostic(self):
        self.config["limits"]["max_stage_retries"] = 2
        e = self.create()
        self.step()  # Enter manuscript_map.
        failure_messages = ["synthetic validation error: missing section", "synthetic second failure"]
        calls = 0

        def failed_validation(argv, cwd, stdout, stderr, timeout, byte_limit, tool_limit, per_tool_timeout_sec=None):
            nonlocal calls
            call = calls
            calls += 1
            message = {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop",
                       "model": "mock", "content": [{"type": "text", "text": json.dumps({"summary": "mock"})}],
                       "usage": {"totalTokens": 2, "cost": {"total": 0.1}}}}
            stdout.write_text(json.dumps(message) + "\n" + json.dumps({"type": "agent_settled"}) + "\n")
            raise ValueError(failure_messages[call])

        with patch.object(e, "runtime_check", return_value=[sys.executable, "unused"]):
            with patch("workflow_engine.capture", side_effect=failed_validation):
                with self.assertRaisesRegex(ValueError, "synthetic second failure"):
                    e.execute()
        first_prompt = (e.directory / "prompts/manuscript_map-r1-a1.md").read_text()
        retry_prompt = (e.directory / "prompts/manuscript_map-r1-a2.md").read_text()
        self.assertNotIn("RETRY DIAGNOSTIC", first_prompt)
        self.assertIn("RETRY DIAGNOSTIC", retry_prompt)
        self.assertIn("synthetic validation error: missing section", retry_prompt)
        self.assertIn("Change the approach", retry_prompt)

    def test_evaluator_tool_calls_have_individual_wall_clock_cap(self):
        code = (
            "import json,time; "
            "print(json.dumps({'type':'tool_execution_start','toolCallId':'c1','toolName':'bash'}),flush=True); "
            "time.sleep(5)"
        )
        with self.assertRaisesRegex(ValueError, "bash exceeded 1s per-call budget"):
            capture([sys.executable, "-c", code], self.root, self.root / "tool.out",
                    self.root / "tool.err", 5, 10000, 10, per_tool_timeout_sec=1)

    def test_timeout_kills_detached_tool_descendant(self):
        # Reproduce a Pi tool that launches a new process group and survives
        # os.killpg(launcher.pid) unless descendants are killed first.
        pid_file = self.root / "detached.pid"
        parent_code = (
            "import subprocess,sys,time; "
            "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'],"
            "start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); "
            f"open({str(pid_file)!r},'w').write(str(p.pid)); "
            "time.sleep(30)"
        )
        child_pid = None
        try:
            with self.assertRaisesRegex(ValueError, "timeout"):
                capture([sys.executable, "-c", parent_code], self.root,
                        self.root / "out", self.root / "err", 1, 10000, 10)
            child_pid = int(pid_file.read_text())
            for _ in range(20):
                status = subprocess.run(["ps", "-o", "stat=", "-p", str(child_pid)],
                                        capture_output=True, text=True).stdout.strip()
                if not status or status.startswith("Z"):
                    break
                time.sleep(0.05)
            else:
                self.fail(f"Detached tool process {child_pid} survived capture timeout")
        finally:
            if child_pid:
                try:
                    os.kill(child_pid, 9)
                except ProcessLookupError:
                    pass

    def test_interrupt_kills_detached_tool_descendant(self):
        pid_file = self.root / "interrupt-child.pid"
        child_code = (
            "import subprocess,sys,time; "
            "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'],"
            "start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); "
            f"open({str(pid_file)!r},'w').write(str(p.pid)); time.sleep(30)"
        )
        runner_code = (
            "import sys; " + f"sys.path.insert(0,{str(AUTOMATION)!r}); "
            "from pathlib import Path; from workflow_engine import capture; "
            f"capture([sys.executable,'-c',{child_code!r}],Path({str(self.root)!r}),"
            f"Path({str(self.root / 'out')!r}),Path({str(self.root / 'err')!r}),30,10000,10)"
        )
        runner = subprocess.Popen([sys.executable, "-c", runner_code],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        child_pid = None
        try:
            for _ in range(100):
                if pid_file.exists():
                    break
                time.sleep(0.02)
            self.assertTrue(pid_file.exists(), "Synthetic tool never started")
            child_pid = int(pid_file.read_text())
            os.kill(runner.pid, signal.SIGINT)
            runner.wait(timeout=5)
            for _ in range(20):
                status = subprocess.run(["ps", "-o", "stat=", "-p", str(child_pid)],
                                        capture_output=True, text=True).stdout.strip()
                if not status or status.startswith("Z"):
                    break
                time.sleep(0.05)
            else:
                self.fail(f"Detached tool process {child_pid} survived interruption")
        finally:
            if runner.poll() is None:
                runner.kill()
                runner.wait()
            if child_pid:
                try:
                    os.kill(child_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def test_execute_process_failure_is_failed_and_usage_unknown(self):
        e = self.create()
        self.step()  # manuscript_map is an agent stage
        with patch.object(e, "runtime_check", return_value=[sys.executable, "-c", "raise SystemExit(9)"]):
            with self.assertRaises(ValueError):
                e.execute()
        self.assertEqual(e.stage, "failed")
        self.assertFalse(e.state["costs"]["complete"])
        self.assertFalse(e.state["usage"]["manuscript_map-r1-a1"]["complete"])

    def test_recover_interrupted_attempt_marks_usage_unknown_and_fails_closed(self):
        e = self.create()
        self.step()  # Enter manuscript_map.
        attempt = "manuscript_map-r1-a1"
        e.state["attempts"]["manuscript_map-r1"] = 1
        e.state["inflight_attempt"] = {"stage": "manuscript_map", "stage_key": "manuscript_map-r1",
                                       "attempt": attempt, "started_utc": "synthetic"}
        path = e.directory / "logs" / (attempt + ".stdout.jsonl")
        message = {"type": "message_end", "message": {"role": "assistant", "stopReason": "toolUse",
                   "content": [], "usage": {"totalTokens": 7, "cost": {"total": 0.3}}}}
        path.write_text(json.dumps(message) + "\n")
        e.save()
        main(["recover-interrupted", "--run-id", "test"], root=self.root)
        recovered = Engine(self.root, "test")
        self.assertEqual(recovered.stage, "failed")
        self.assertEqual(recovered.state["failed_stage"], "manuscript_map")
        self.assertFalse(recovered.state["costs"]["complete"])
        self.assertEqual(recovered.state["usage"][attempt]["cost_usd"], 0.3)
        recovered.resume_failed()
        with self.assertRaisesRegex(ValueError, "usage unknown"):
            recovered.execute()

    def test_execute_recovers_persisted_inflight_attempt_before_relaunch(self):
        e = self.create()
        self.step()  # Enter manuscript_map.
        attempt = "manuscript_map-r1-a1"
        e.state["attempts"]["manuscript_map-r1"] = 1
        e.state["inflight_attempt"] = {"stage": "manuscript_map", "stage_key": "manuscript_map-r1",
                                       "attempt": attempt, "started_utc": "synthetic"}
        log = e.directory / "logs" / (attempt + ".stdout.jsonl")
        log.write_text(json.dumps({"type": "message_end", "message": {
            "role": "assistant", "stopReason": "toolUse", "content": [],
            "usage": {"totalTokens": 1, "cost": {"total": 0.1}}}}) + "\n")
        e.save()
        with self.assertRaisesRegex(ValueError, "Recovered interrupted attempt"):
            e.execute()
        self.assertEqual(e.stage, "failed")
        self.assertEqual(e.state["attempts"]["manuscript_map-r1"], 1)
        self.assertFalse(e.state["costs"]["complete"])

    def test_reconcile_unknown_usage_and_resume_same_run(self):
        e = self.create()
        self.step()  # Enter manuscript_map.
        failed = self.root / "failed-agent.py"
        failed.write_text("raise SystemExit(9)\n")
        with patch.object(e, "runtime_check", return_value=[sys.executable, str(failed)]):
            with self.assertRaisesRegex(ValueError, "exited 9"):
                e.execute()
        self.assertEqual(e.stage, "failed")
        e.resume_failed()
        with self.assertRaisesRegex(ValueError, "usage unknown"):
            e.execute()

        main(["reconcile-usage", "--run-id", "test", "--attempt", "manuscript_map-r1-a1",
              "--cost-usd", "0.25", "--actor", "billing-reviewer",
              "--note", "Matched provider invoice line item"], root=self.root)
        e = Engine(self.root, "test")
        self.assertTrue(e.state["costs"]["complete"])
        self.assertEqual(e.state["costs"]["total_usd"], 0.25)
        self.assertEqual(e.state["usage"]["manuscript_map-r1-a1"]["source"], "human-reconciled")

        answer = payload(e)
        success = self.root / "successful-agent.py"
        event = {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop",
                 "model": "mock", "content": [{"type": "text", "text": json.dumps(answer)}],
                 "usage": {"totalTokens": 2, "cost": {"total": 0.1}}}}
        success.write_text("import json\nprint(json.dumps(" + repr(event) + "))\nprint('{\\\"type\\\":\\\"agent_settled\\\"}')\n")
        with patch.object(e, "runtime_check", return_value=[sys.executable, str(success)]):
            e.execute()
        self.assertEqual(e.stage, "text_review")
        self.assertTrue(e.state["costs"]["complete"])
        self.assertEqual(e.state["costs"]["total_usd"], 0.35)

    def test_cost_reports_include_active_and_archived(self):
        e = self.create()
        e.record_usage("mock-a1", {"cost_usd": 1.25, "complete": True})
        self.assertEqual(cost_rows(self.root)[0]["total_usd"], 1.25)
        self.select()
        self.until("release_gate")
        e.release("human", "mock", e.state["verified_worktree_sha256"])
        rows = cost_rows(self.root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["version_id"], "V1")

    def test_partial_acceptance_only_approved_claim_reaches_writer(self):
        e = self.create()
        self.until("researcher")
        data = payload(e)
        second = copy.deepcopy(data["proposals"][0])
        second["id"] = "R1P2"
        second["new_step"] = "Different synthetic candidate"
        data["proposals"].append(second)
        e.record(data, e.job())
        data = payload(e)
        data["selected_ids"].append("R1P2")
        data["assessments"].append({"id": "R1P2", "verdict": "SELECT", "reason": "Distinct synthetic direction"})
        e.record(data, e.job())
        e.approve_research(["R1P1", "R1P2"], "human", "Review both")
        self.until("evaluator")
        data = payload(e)
        data["assessments"][1]["verdict"] = "REJECT"
        e.record(data, e.job())
        self.step()
        self.assertEqual([a["id"] for a in e.latest("approved_bundle")["claims"]], ["R1P1"])

    def test_external_record_requires_emitted_job_and_attestation(self):
        e = self.create()
        p = self.root / "external.json"
        save_json(p, payload(e))
        with self.assertRaises(SystemExit):
            main(["record", "--run-id", "test", "--output", str(p), "--actor", "human", "--note", "mock"], root=self.root)
        e.emit()
        main(["record", "--run-id", "test", "--output", str(p), "--actor", "human", "--note", "SYNTHETIC TEST ONLY"], root=self.root)
        self.assertEqual(Engine(self.root, "test").stage, "manuscript_map")

    def test_runtime_check_binds_to_job_and_required_controls(self):
        self.config["data_sharing_approved"] = True
        # Synthetic trusted-launcher fixture; this does NOT implement a sandbox.
        launcher = self.root / "mock-launcher"
        launcher.write_text("#!/usr/bin/env python3\nimport json,hashlib,sys\np=sys.argv[2]\nr={k:True for k in "
                            + repr(["whole_process_isolation", "credentials_outside_workers", "read_only_inputs", "scoped_writes", "network_policy", "tool_budgets", "check_budgets_verified", "model_verified", "tools_verified"])
                            + "}\nr['job_sha256']=hashlib.sha256(open(p,'rb').read()).hexdigest()\nprint(json.dumps(r))\n")
        launcher.chmod(0o755)
        self.config["launcher_argv"] = [str(launcher)]
        self.config["launcher_sha256"] = digest(launcher)
        e = self.create()
        job, _ = e.emit()
        self.assertEqual(e.runtime_check(job), [str(launcher)])
        launcher.write_text("tampered")
        with self.assertRaisesRegex(ValueError, "pinned or changed"):
            e.runtime_check(job)

    def test_evaluator_rejects_unsupported_or_reworded_claim(self):
        e = self.create()
        self.select()
        self.until("evaluator")
        data = payload(e)
        data["assessments"][0]["claim"] = "An unproved stronger statement"
        with self.assertRaisesRegex(ValueError, "match SUPPORTED"):
            e.record(data, e.job())
        data = payload(e)
        data["assessments"][0]["citations"] = []
        with self.assertRaisesRegex(ValueError, "prior-work citations"):
            e.record(data, e.job())

    def test_evaluator_allows_missing_citations_for_correction_like_extension(self):
        e = self.create()
        self.select()
        self.until("evaluator")
        original_latest = e.latest

        def fake_latest(stage):
            data = original_latest(stage)
            if stage == "researcher":
                data = copy.deepcopy(data)
                p = data["proposals"][0]
                p["kind"] = "extension"
                p["target"] = "Fix undefined symbol and unsupported active claim"
                p["expected_benefit"] = "Correctness repair of active theorem"
            return data

        data = payload(e)
        data["assessments"][0]["citations"] = []
        with patch.object(e, "latest", side_effect=fake_latest):
            e.record(data, e.job())
        self.assertEqual(e.stage, "editorial_decision")

    def test_failed_writer_edits_are_preserved_then_rolled_back(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("writer")
        baseline = e._writer_attempt_baseline()
        main = e.directory / "worktree" / e.config["main_tex"]
        catechism = e.directory / "worktree" / e.config["writer_files"][1]
        main.write_text(main.read_text().replace("Baseline paragraph.", "Leaked failed edit."))
        catechism.write_text(catechism.read_text() + "% leaked failed edit\n")
        diagnostic = e._rollback_writer_attempt("writer-r1-a1", baseline)
        self.assertIsNotNone(diagnostic)
        self.assertIn("Leaked failed edit", diagnostic.read_text())
        self.assertIn("leaked failed edit", diagnostic.read_text())
        self.assertEqual(main.read_bytes(), baseline[e.config["main_tex"]])
        self.assertEqual(catechism.read_bytes(), baseline[e.config["writer_files"][1]])
        e.assert_current()

    def test_writer_job_includes_blocker_keyword_controls(self):
        self.config["enable_research"] = False
        self.config["enforce_writer_blocker_keywords"] = True
        self.config["required_blocker_keywords"] = ["alpha-spread"]
        e = self.create()
        self.until("writer")
        job = e.job()
        self.assertTrue(job["enforce_writer_blocker_keywords"])
        self.assertEqual(job["required_blocker_keywords"], ["alpha-spread"])

    def test_writer_blocker_keyword_precheck(self):
        self.config["enable_research"] = False
        self.config["enforce_writer_blocker_keywords"] = True
        self.config["required_blocker_keywords"] = ["must-appear-in-patch"]
        e = self.create()
        self.until("writer")
        data = payload(e)
        path = e.directory / "worktree" / e.config["main_tex"]
        path.write_text(path.read_text().replace("Baseline paragraph.", "\\writerrevision{Synthetic revised paragraph.}"))
        with self.assertRaisesRegex(ValueError, "blocker-closure precheck"):
            e.record(data, e.job())

    def test_writer_payload_normalizes_structured_unresolved_items(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("writer")
        data = payload(e)
        data["unresolved"] = [{"id": "R1P4", "reason": "Need broader scope approval"}, ""]
        data["unresolved_claim_ids"] = ["R1P4"]
        data["applied_claim_ids"] = []
        with self.assertRaisesRegex(ValueError, "account for exactly"):
            # Force another schema issue so we can inspect normalization without
            # accidentally passing the stage.
            data["applied_edit_ids"] = []
            e.record(data, e.job())
        data["changed_files"] = ["worktree/" + self.config["main_tex"]]
        normalized = e._normalize_writer_payload(data)
        self.assertEqual(normalized["unresolved"], ["R1P4: Need broader scope approval"])
        self.assertEqual(normalized["changed_files"], [self.config["main_tex"]])

    def test_writer_cannot_silently_omit_approved_work_or_claim_empty_diff(self):
        self.config["enable_research"] = False
        e = self.create()
        self.until("writer")
        data = payload(e)
        data["applied_edit_ids"] = []
        with self.assertRaisesRegex(ValueError, "account for exactly"):
            e.record(data, e.job())
        data = payload(e)
        data["changed_files"] = []
        with self.assertRaisesRegex(ValueError, "diff is empty"):
            e.record(data, e.job())

    def test_nested_and_compaction_usage_are_counted_once(self):
        events = [
            {"type": "message_end", "message": {"role": "toolResult", "usage": {"totalTokens": 2, "cost": {"total": 0.2}}}},
            {"type": "compaction_end", "result": {"usage": {"totalTokens": 3, "cost": {"total": 0.3}}}},
            {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "usage": {"totalTokens": 5, "cost": {"total": 0.5}}, "content": [{"type": "text", "text": "{}"}]}},
            {"type": "agent_settled"},
        ]
        path = self.root / "usage.jsonl"
        path.write_text("\n".join(json.dumps(e) for e in events))
        _, usage, error = parse_agent_stream(path, 10000)
        self.assertIsNone(error)
        self.assertEqual(usage["cost_usd"], 1.0)
        self.assertEqual(usage["total_tokens"], 10)
        self.assertTrue(usage["complete"])

    def test_cost_budget_blocks_before_new_execution(self):
        e = self.create()
        e.record_usage("synthetic", {"cost_usd": e.config["limits"]["max_cost_usd"], "complete": True})
        with self.assertRaisesRegex(ValueError, "Cost budget"):
            e.execute()
        self.assertEqual(e.stage, "baseline_build")

    def test_stage_retry_limit(self):
        self.config["limits"]["max_stage_retries"] = 2
        e = self.create()
        with patch.object(e, "runtime_check", return_value=["echo"]):
            with patch("workflow_engine.capture", side_effect=ValueError("synthetic failure")):
                with self.assertRaises(ValueError):
                    e.execute()
        self.assertEqual(e.state["attempts"]["baseline_build-r1"], 2)
        self.assertEqual(e.stage, "failed")

    def test_resume_failed_restores_failed_stage(self):
        self.config["limits"]["max_stage_retries"] = 1
        e = self.create()
        with patch.object(e, "runtime_check", return_value=["echo"]):
            with patch("workflow_engine.capture", side_effect=ValueError("synthetic failure")):
                with self.assertRaises(ValueError):
                    e.execute()
        self.assertEqual(e.stage, "failed")
        e.resume_failed()
        self.assertEqual(e.stage, "baseline_build")
        self.assertIsNone(e.state.get("blocker"))

    def test_resume_failed_clears_stale_final_artifact(self):
        e = self.create()
        artifact = e.directory / "artifacts" / "final_cosmetics-r1.json"
        artifact.write_text("{}")
        e.state["artifacts"]["final_cosmetics-r1"] = {"path": "artifacts/final_cosmetics-r1.json", "sha256": digest(artifact)}
        e.state["current_stage"] = "failed"
        e.state["failed_stage"] = "final_cosmetics"
        e.save()
        e.resume_failed()
        self.assertEqual(e.stage, "final_cosmetics")
        self.assertNotIn("final_cosmetics-r1", e.state["artifacts"])
        self.assertFalse(artifact.exists())

    def test_resume_failed_requires_adoption_on_implementation_mismatch(self):
        e = self.create()
        e.state["current_stage"] = "failed"
        e.state["failed_stage"] = "baseline_build"
        e.state["implementation_sha256"] = "stale-hash"
        e.save()
        with self.assertRaisesRegex(ValueError, "adopt-implementation"):
            e.resume_failed()
        with self.assertRaisesRegex(ValueError, "requires --actor and --note"):
            e.resume_failed(adopt_implementation=True)
        e.resume_failed(adopt_implementation=True, actor="tester", note="resume after parser fix")
        self.assertEqual(e.stage, "baseline_build")
        self.assertTrue(any(a.get("type") == "implementation_adoption" for a in e.state["approvals"]))

    def test_adopt_role_models_is_audited_and_keeps_run_resumable(self):
        e = self.create()
        candidate = copy.deepcopy(e.config)
        candidate["roles"]["mapper"]["model"] = "MIT-parley/openai/gpt-test"
        candidate_path = self.root / "models.json"
        save_json(candidate_path, candidate)
        self.assertTrue(e.adopt_role_models(candidate_path, "tester", "replace unavailable model"))
        reloaded = Engine(self.root, "test")
        reloaded.assert_current()
        self.assertEqual(reloaded.config["roles"]["mapper"]["model"], "MIT-parley/openai/gpt-test")
        approval = reloaded.state["approvals"][-1]
        self.assertEqual(approval["type"], "role_model_adoption")
        self.assertNotEqual(approval["from_config_sha256"], approval["to_config_sha256"])

    def test_adopt_role_models_rejects_other_config_changes_and_inflight_attempts(self):
        e = self.create()
        candidate = copy.deepcopy(e.config)
        candidate["limits"]["max_cost_usd"] += 1
        candidate_path = self.root / "models.json"
        save_json(candidate_path, candidate)
        with self.assertRaisesRegex(ValueError, "may only change"):
            e.adopt_role_models(candidate_path, "tester", "not model-only")
        candidate = copy.deepcopy(e.config)
        candidate["roles"]["mapper"]["model"] = "MIT-parley/openai/gpt-test"
        save_json(candidate_path, candidate)
        e.state["inflight_attempt"] = {"attempt": "synthetic"}
        e.save()
        with self.assertRaisesRegex(ValueError, "Recover"):
            e.adopt_role_models(candidate_path, "tester", "model-only")

    def test_adopt_role_models_cli(self):
        e = self.create()
        candidate = copy.deepcopy(e.config)
        candidate["roles"]["writer"]["model"] = "MIT-parley/openai/gpt-writer"
        candidate_path = self.root / "models.json"
        save_json(candidate_path, candidate)
        main(["adopt-models", "--run-id", "test", "--config", str(candidate_path),
              "--actor", "tester", "--note", "requested model migration"], root=self.root)
        self.assertEqual(Engine(self.root, "test").config["roles"]["writer"]["model"],
                         "MIT-parley/openai/gpt-writer")

    def test_adopt_launcher_hash_is_audited(self):
        launcher = self.root / "launcher"
        launcher.write_text("version one")
        self.config["launcher_argv"] = [str(launcher)]
        self.config["launcher_sha256"] = digest(launcher)
        e = self.create()
        launcher.write_text("version two")
        self.assertTrue(e.adopt_launcher("tester", "validated launcher fix"))
        reloaded = Engine(self.root, "test")
        reloaded.assert_current(allow_implementation_change=True)
        self.assertEqual(reloaded.config["launcher_sha256"], digest(launcher))
        self.assertEqual(reloaded.state["approvals"][-1]["type"], "launcher_adoption")

    def test_increase_budget_is_additive_audited_and_keeps_run_current(self):
        e = self.create()
        old_cap = float(e.config["limits"]["max_cost_usd"])
        self.assertEqual(e.increase_budget(10, "tester", "authorized extra budget"), old_cap + 10)
        reloaded = Engine(self.root, "test")
        reloaded.assert_current()
        self.assertEqual(reloaded.config["limits"]["max_cost_usd"], old_cap + 10)
        approval = reloaded.state["approvals"][-1]
        self.assertEqual(approval["type"], "budget_increase")
        self.assertEqual(approval["amount_usd"], 10)
        self.assertEqual(approval["from_max_cost_usd"], old_cap)
        self.assertEqual(approval["to_max_cost_usd"], old_cap + 10)

    def test_increase_tool_calls_is_additive_and_audited(self):
        e = self.create()
        old = int(e.config["limits"]["max_tool_calls"])
        self.assertEqual(e.increase_tool_calls(10, "tester", "need more diagnostics"), old + 10)
        reloaded = Engine(self.root, "test")
        self.assertEqual(reloaded.config["limits"]["max_tool_calls"], old + 10)
        self.assertEqual(reloaded.state["approvals"][-1]["type"], "tool_call_budget_increase")

    def test_increase_budget_rejects_invalid_amount_and_inflight_attempt(self):
        e = self.create()
        for amount in (0, -1, float("inf"), float("nan")):
            with self.assertRaisesRegex(ValueError, "finite positive"):
                e.increase_budget(amount, "tester", "invalid")
        e.state["inflight_attempt"] = {"attempt": "synthetic"}
        e.save()
        with self.assertRaisesRegex(ValueError, "Recover"):
            e.increase_budget(10, "tester", "blocked while active")

    def test_increase_budget_cli(self):
        e = self.create()
        old_cap = float(e.config["limits"]["max_cost_usd"])
        main(["increase-budget", "--run-id", "test", "--amount-usd", "10",
              "--actor", "tester", "--note", "authorized extra budget"], root=self.root)
        self.assertEqual(Engine(self.root, "test").config["limits"]["max_cost_usd"], old_cap + 10)

    def test_resume_human_gate_restores_final_stage(self):
        e = self.create()
        artifact = e.directory / "artifacts" / "final_cosmetics-r1.json"
        artifact.write_text("{}")
        e.state["artifacts"]["final_cosmetics-r1"] = {"path": "artifacts/final_cosmetics-r1.json", "sha256": digest(artifact)}
        e.state["current_stage"] = "human_gate"
        e.state["blocker"] = "final_cosmetics failed; inspect findings and start a new run after resolving"
        e.save()
        e.resume_human_gate("tester", "renderer fixed")
        self.assertEqual(e.stage, "final_cosmetics")
        self.assertIsNone(e.state.get("blocker"))
        self.assertNotIn("final_cosmetics-r1", e.state["artifacts"])
        self.assertFalse(artifact.exists())

    def test_resume_human_gate_cli(self):
        e = self.create()
        e.state["current_stage"] = "human_gate"
        e.state["blocker"] = "final_text failed; inspect findings and start a new run after resolving"
        e.save()
        main(["resume-human-gate", "--run-id", "test", "--actor", "tester", "--note", "retry final review"], root=self.root)
        self.assertEqual(Engine(self.root, "test").stage, "final_text")

    def test_resume_failed_cli(self):
        self.config["limits"]["max_stage_retries"] = 1
        e = self.create()
        with patch.object(e, "runtime_check", return_value=["echo"]):
            with patch("workflow_engine.capture", side_effect=ValueError("synthetic failure")):
                with self.assertRaises(ValueError):
                    e.execute()
        main(["resume-failed", "--run-id", "test"], root=self.root)
        self.assertEqual(Engine(self.root, "test").stage, "baseline_build")

    def test_run_lock(self):
        with run_lock(self.root, "lock"):
            with self.assertRaises(ValueError):
                with run_lock(self.root, "lock"):
                    pass

    def test_duplicate_json_keys_rejected(self):
        path = self.root / "bad.json"
        path.write_text('{"decision":"FAIL","decision":"PASS"}')
        with self.assertRaises(ValueError):
            read_json(path)


if __name__ == "__main__":
    unittest.main()
