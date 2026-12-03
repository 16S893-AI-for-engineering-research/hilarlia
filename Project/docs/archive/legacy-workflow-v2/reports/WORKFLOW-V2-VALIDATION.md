# Workflow v2 implementation validation

Task: TASK-22. Scope: orchestration, contracts, prompts, documentation and offline tests.

## Results

- `python3 -m unittest discover -s docs/automation/tests -v` — **39 tests passed**.
- `python3 -m py_compile docs/automation/workflow_*.py` — passed.
- `bash -n workflow` — passed.
- `./workflow help`, `run --help`, `approve-research --help`, `approve-release --help`
  — checked against documented CLI; no decision override flags.
- Actual-source smoke: copied the current `Work-In-Progress`, `WINS-LatexInclusion` and
  `skills` trees into a temporary project, initialized a v2 run, emitted its baseline
  job and checked integrity. **60 source files** snapshotted. Stale main PDF excluded;
  required figure PDF preserved. No build/agent executed. Temporary project removed.
- Live main manuscript SHA256 after smoke:
  `012cdbf9032c15711be854a318b62f06f9b4807b4d462252f8aebd2e73d041f7`.
  The before/after hashes matched; no scientific manuscript edits were made.

## Tested behavior

| Requirement | Evidence |
|---|---|
| Frozen inputs and fresh handoffs | Snapshot/config integrity, current-review dependencies, stale envelope/evidence rejection; actual-source init/emit smoke |
| Research loop and editorial fallback | Successful research path, disabled research, empty candidate portfolio, bounded exploration/development retries, human shortlist/skip |
| Technique/candidate provenance | Distinct scout IDs, proposal technique references, per-candidate selection and accepted-claim matching in contracts; synthetic end-to-end flow |
| Numerical gate | Design approval before execution, rejection blocks execution, accepted hashed assets copied into worktree |
| Approved writing only | Partial acceptance excludes rejected claims; scientific findings cannot be approved as editorial; exact applied/unresolved coverage; empty-diff claim rejected |
| Revised-output review | Writer scope diff, pre-abstract/Notation preservation, current-worktree binding, old-PDF rejection, normal and disabled build-variant requirements |
| Human release | No archive before approval, wrong hash/mutation rejected, final FAIL cannot be bypassed, archived paper matches verified worktree rather than later live edits |
| Runtime failures | Unconfigured launcher blocked, launcher pin checked, process exit/timeout/output/tool bounds, failed/unfinished streams rejected, final settlement required |
| Usage | All completed assistant turns, reported nested model and compaction usage counted once; unknown/interrupted usage flagged; cost budget blocks next execution |
| Compatibility | Legacy status/cost inspection, v1 execution blocked, active and archived costs, unique IDs and per-run locking |

All test claims/proofs/PDFs/agent outputs are **synthetic fixtures** in temporary directories.
The mock launcher attests controls only to test the interface; it is NOT a sandbox.

## Not validated / live blockers

No paid model calls, live literature searches, numerical experiments or actual LaTeX builds
were run. Model availability/effective effort, provider data handling, PDF rendering,
web retrieval, numerical dependencies and real sandbox enforcement remain unverified.
The default config intentionally leaves `data_sharing_approved: false` and
`launcher_argv: []`. An operator must provision and test the adapter described in
`docs/automation/LAUNCHER-CONTRACT.md` before live execution.

These tests establish orchestration behavior, not mathematical correctness, novelty,
research quality or real isolation. A first scientific pilot should compare one fixed
bottleneck/writing section against the prior workflow under comparable budgets and
independent human judgment. No baseline-versus-v2 quality gain is claimed yet.
