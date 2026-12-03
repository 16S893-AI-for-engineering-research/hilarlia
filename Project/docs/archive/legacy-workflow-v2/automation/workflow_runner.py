#!/usr/bin/env python3
"""CLI for the version-2 paper workflow. Legacy runs are inspection-only."""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from datetime import datetime
from pathlib import Path

from workflow_engine import (Engine, GATES, VERSION, init_run, read_json, resolve_run,
                             run_lock, safe_id, now)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "docs/automation/workflow.config.json"


def inspect(root, run_id):
    directory = resolve_run(root, run_id)
    return directory, read_json(directory / "state.json")


def show_status(root, run_id):
    directory, state = inspect(root, run_id)
    print(f"Run: {run_id}\nProtocol: {state.get('schema_version', 'legacy (inspection-only)')}\nDirectory: {directory}\nStage: {state['current_stage']}")
    if state.get("schema_version") == VERSION:
        print(f"Exploration round: {state['exploration_round']}; development round: {state['development_round']}")
        print(f"Selected IDs: {state['selected_ids']}")
        print(f"Research outcome: {state.get('research_outcome', 'pending')}")
    if state.get("blocker"):
        print(f"Blocker: {state['blocker']}")
    if state.get("verified_worktree_sha256"):
        print(f"Verified worktree SHA256: {state['verified_worktree_sha256']}")
    print("Costs:", json.dumps(state.get("costs", {}), indent=2))
    print("Artifacts:", json.dumps(state.get("artifacts", {}), indent=2))


def _fmt_bytes(num):
    units = ["B", "KB", "MB", "GB"]
    value = float(num)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f}{unit}" if unit != "B" else f"{int(value)}B"
        value /= 1024


def watch_status(root, run_id, interval=2.0, clear_screen=True, once=False):
    interval = max(0.2, float(interval))
    while True:
        directory, state = inspect(root, run_id)
        if clear_screen:
            print("\033[2J\033[H", end="")
        now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{now_ts}] workflow watch")
        print(f"Run: {run_id}")
        print(f"Directory: {directory}")
        print(f"Stage: {state['current_stage']}")
        if state.get("schema_version") == VERSION:
            print(f"Exploration round: {state['exploration_round']}; development round: {state['development_round']}")
            print(f"Selected IDs: {state['selected_ids']}")
            print(f"Research outcome: {state.get('research_outcome', 'pending')}")
        if state.get("blocker"):
            print(f"Blocker: {state['blocker']}")
        costs = state.get("costs", {})
        print(f"Total cost: {costs.get('currency', 'USD')} {float(costs.get('total_usd', 0.0)):.6f}")

        attempts = state.get("attempts", {})
        if attempts:
            tail = list(attempts.items())[-6:]
            print("Recent attempts:")
            for key, count in tail:
                print(f"  - {key}: {count}")

        history = state.get("history", [])
        if history:
            print("Recent history:")
            for item in history[-8:]:
                print(f"  - {item.get('at', '?')} | {item.get('message', '')}")

        logs_dir = directory / "logs"
        if logs_dir.is_dir():
            recent_logs = sorted(logs_dir.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)[:6]
            if recent_logs:
                print("Recent logs:")
                for path in recent_logs:
                    st = path.stat()
                    mtime = datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S")
                    print(f"  - {mtime} {_fmt_bytes(st.st_size):>8} {path.name}")

        if once:
            return
        try:
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopped watch.")
            return


def cost_rows(root, run_id=None):
    if run_id:
        directory, state = inspect(root, run_id)
        states = [(directory, state)]
    else:
        paths = list((root / "active").glob("*/state.json")) + list((root / "AI-Versions").glob("V*/workflow/*/state.json"))
        states = [(p.parent, read_json(p)) for p in sorted(paths)]
    rows = []
    for directory, state in states:
        cost = state.get("costs", {})
        rows.append({"version_id": state.get("version_id") or "active", "run_id": state["run_id"],
                     "current_stage": state["current_stage"], "currency": cost.get("currency", "USD"),
                     "total_usd": cost.get("total_usd", 0), "complete": cost.get("complete", "legacy/unknown"),
                     "stage_costs_json": json.dumps(cost.get("by_stage_usd", {}), sort_keys=True), "run_dir": str(directory)})
    return rows


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("init", "full"):
        p = sub.add_parser(name, help="Create frozen snapshot" + (" and run to next human gate" if name == "full" else ""))
        p.add_argument("--run-id", required=True)
        p.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    for name in ("emit", "run", "autorun", "status"):
        p = sub.add_parser(name)
        p.add_argument("--run-id", required=True)
    p = sub.add_parser("watch", help="Live status view with recent history and log activity")
    p.add_argument("--run-id", required=True)
    p.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds (default: 2.0)")
    p.add_argument("--no-clear", action="store_true", help="Do not clear the terminal between refreshes")
    p.add_argument("--once", action="store_true", help="Render one snapshot and exit")
    p = sub.add_parser("resume-failed", help="Resume a fail-closed run from failed_stage")
    p.add_argument("--run-id", required=True)
    p.add_argument("--adopt-implementation", action="store_true", help="Allow resume after local workflow code changes")
    p.add_argument("--actor", help="Required with --adopt-implementation")
    p.add_argument("--note", help="Required with --adopt-implementation")
    p = sub.add_parser("resume-human-gate", help="Resume a run from human_gate to a final review stage")
    p.add_argument("--run-id", required=True)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p.add_argument("--stage", help="Optional explicit final stage, e.g. final_cosmetics")
    p = sub.add_parser("recover-interrupted", help="Fail-close an attempt left in-flight by an externally killed runner")
    p.add_argument("--run-id", required=True)
    p = sub.add_parser("adopt-implementation", help="Acknowledge local workflow code changes for an existing run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("adopt-models", help="Audit role model/thinking changes for an existing run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--config", required=True, type=Path)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("increase-budget", help="Audit an additive cost-cap increase for an existing run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--amount-usd", required=True, type=float)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("increase-tool-calls", help="Audit an additive max_tool_calls increase for an existing run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--additional-calls", required=True, type=int)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("adopt-launcher", help="Audit the configured launcher file hash for an existing run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("record", help="Import externally executed job with human provenance attestation")
    p.add_argument("--run-id", required=True)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True, help="How isolated execution and supplied evidence were verified")
    p.add_argument("--cost-usd", type=float, help="Total external agent cost, including all turns (required for agent stages)")
    p = sub.add_parser("approve-research", help="Approve shortlisted directions or skip research; never accepts scientific claims")
    p.add_argument("--run-id", required=True)
    pick = p.add_mutually_exclusive_group(required=True)
    pick.add_argument("--ids", nargs="+")
    pick.add_argument("--skip", action="store_true")
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p = sub.add_parser("approve-release", help="Archive the exact human-approved verified worktree, without changing live manuscript")
    p.add_argument("--run-id", required=True)
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True)
    p.add_argument("--worktree-sha256", required=True)
    p = sub.add_parser("reconcile-usage", help="Reconcile an incomplete attempt against provider billing before paid resume")
    p.add_argument("--run-id", required=True)
    p.add_argument("--attempt", required=True, help="Exact usage key, e.g. evaluator-r1-a2")
    p.add_argument("--cost-usd", required=True, type=float, help="Verified total cost for this attempt")
    p.add_argument("--actor", required=True)
    p.add_argument("--note", required=True, help="Provider billing evidence used for reconciliation")
    p = sub.add_parser("cost")
    pick = p.add_mutually_exclusive_group(required=True)
    pick.add_argument("--run-id")
    pick.add_argument("--all", action="store_true")
    p.add_argument("--csv", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "status":
            show_status(root, args.run_id)
            return
        if args.cmd == "watch":
            watch_status(root, args.run_id, interval=args.interval, clear_screen=not args.no_clear, once=args.once)
            return
        if args.cmd == "cost":
            rows = cost_rows(root, args.run_id)
            print(json.dumps(rows, indent=2))
            print(f"Recorded total USD: {sum(float(r['total_usd']) for r in rows):.6f} (check completeness per run)")
            if args.csv:
                args.csv.parent.mkdir(parents=True, exist_ok=True)
                with args.csv.open("w", newline="") as f:
                    keys = list(rows[0]) if rows else ["run_id", "total_usd", "complete"]
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(rows)
            return
        safe_id(args.run_id)
        with run_lock(root, args.run_id):
            if args.cmd in ("init", "full"):
                engine = init_run(root, args.config, args.run_id)
                print(f"Initialized: {engine.directory}")
                if args.cmd == "full":
                    engine.autorun()
            else:
                engine = Engine(root, args.run_id)
                if engine.state.get("schema_version") != VERSION:
                    raise ValueError("Legacy run is inspection-only. Initialize a new v2 run")
                if args.cmd == "emit":
                    job, prompt = engine.emit()
                    print(f"Job: {job}\nPrompt: {prompt}")
                elif args.cmd == "run":
                    engine.execute()
                elif args.cmd == "autorun":
                    engine.autorun()
                elif args.cmd == "record":
                    if not args.actor.strip() or not args.note.strip():
                        raise ValueError("External execution requires nonempty human attestation")
                    if args.output.stat().st_size > engine.config["limits"]["max_artifact_bytes"]:
                        raise ValueError("Imported artifact exceeds byte limit")
                    job_path = engine.directory / "jobs" / (engine.key + ".json")
                    if not job_path.is_file():
                        raise ValueError("Emit the job before external execution/import")
                    job = read_json(job_path)
                    if job != engine.job():
                        raise ValueError("Emitted job is stale or changed")
                    if engine.stage not in ("baseline_build", "final_build"):
                        if args.cost_usd is None or not math.isfinite(args.cost_usd) or args.cost_usd < 0:
                            raise ValueError("Report nonnegative total external agent --cost-usd")
                        engine.record_usage(engine.key + "-external", {"cost_usd": args.cost_usd, "complete": True, "source": "human-reported"})
                    engine.record(read_json(args.output), job, {"actor": args.actor, "note": args.note, "at": now()})
                elif args.cmd == "approve-research":
                    engine.approve_research(args.ids or [], args.actor, args.note, args.skip)
                elif args.cmd == "approve-release":
                    print("Archived:", engine.release(args.actor, args.note, args.worktree_sha256))
                elif args.cmd == "resume-failed":
                    engine.resume_failed(args.adopt_implementation, args.actor or "", args.note or "")
                elif args.cmd == "resume-human-gate":
                    engine.resume_human_gate(args.actor, args.note, args.stage or "")
                elif args.cmd == "recover-interrupted":
                    print("Recovered:", json.dumps(engine.recover_interrupted(), indent=2))
                elif args.cmd == "reconcile-usage":
                    engine.reconcile_usage(args.attempt, args.cost_usd, args.actor, args.note)
                elif args.cmd == "adopt-implementation":
                    changed = engine.adopt_implementation(args.actor, args.note)
                    print("Implementation hash updated." if changed else "Implementation hash already current.")
                elif args.cmd == "adopt-models":
                    changed = engine.adopt_role_models(args.config, args.actor, args.note)
                    print("Role models updated." if changed else "Role models already match.")
                elif args.cmd == "increase-budget":
                    cap = engine.increase_budget(args.amount_usd, args.actor, args.note)
                    print(f"Maximum run cost increased to USD {cap:.2f}.")
                elif args.cmd == "increase-tool-calls":
                    limit = engine.increase_tool_calls(args.additional_calls, args.actor, args.note)
                    print(f"max_tool_calls increased to {limit}.")
                elif args.cmd == "adopt-launcher":
                    changed = engine.adopt_launcher(args.actor, args.note)
                    print("Launcher hash updated." if changed else "Launcher hash already current.")
            print(f"Stage: {engine.stage}")
            if engine.stage in GATES:
                print("Stopped at explicit gate; no automatic approval or live-project merge.")
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(f"Workflow stopped: {exc}") from exc


if __name__ == "__main__":
    main()
