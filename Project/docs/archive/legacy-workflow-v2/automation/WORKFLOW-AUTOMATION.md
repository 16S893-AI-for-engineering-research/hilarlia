# Paper workflow v2 — operation and limits

## What changed

V2 replaces the old revision-only round runner with a code-controlled research workflow:
current-paper mapping, fresh writing/research reviews, two technique scouts, distinct
hypotheses, bounded selection/development, human direction approval, optional approved
numerics, independent validation, curated writing, final checks and human release.
See [`../../Agent-Allocations.md`](../../Agent-Allocations.md) for motivation and sources.

**Runtime status:** offline orchestration tests pass; live execution intentionally requires
an operator-supplied, tested sandbox launcher. No real agent, web search, numerical study
or manuscript build is represented as validated by those mocks. Do not run unrestricted
Pi workers to bypass this requirement. See [LAUNCHER-CONTRACT.md](LAUNCHER-CONTRACT.md).

## Files

- `workflow.config.json`: authoritative model/effort, objective, paths, flags and budgets.
- `workflow_runner.py`: CLI, read-only legacy status/cost inspection.
- `workflow_engine.py`: state machine, snapshots, integrity, subprocess bounds, approvals/archive.
- `workflow_protocol.py`: version-2 output schemas and cross-file evidence checks.
- `workflow_prompts.py`: current executable role instructions; old prompt/handoff docs are historical.
- `tests/test_workflow.py`: stdlib offline tests; all scientific artifacts there are synthetic.

Only the standard Python library is required for orchestration. Process-group termination
and locking use POSIX facilities (macOS/Linux). The trusted sandbox needs separately
provisioned Pi, models, web/PDF tools and LaTeX/numerical dependencies.

## Configure before a live run

### Ready-made local MIT-Parley profile

For your current environment, a convenience profile is provided:

- `docs/automation/workflow.config.parley-local.json`
- launcher: `docs/automation/launchers/pi_parley_local_launcher.py`

Use it with:

```bash
./workflow init --run-id parley-local-001 \
  --config docs/automation/workflow.config.parley-local.json
```

This profile is meant for trusted local execution with your Pi+MIT-Parley account.
It is **not** a hardened production sandbox and is intentionally conservative
(`enable_numerical=false`, `max_selected=1`, tighter cost cap, `max_stage_retries=3`).
Keep the default `workflow.config.json` unchanged for fail-closed secure defaults.


Make a private operator config derived from `workflow.config.json`:
1. Confirm `main_tex` and the approved writing-file allowlist.
2. Set a specific research objective. For an initial pilot, constrain it to one bottleneck
   and one writing section; use `max_selected: 1` and a conservative budget.
3. Verify exact models/effort. Current assignments are starting choices, not verified provider availability.
4. Set `enable_research`/`enable_numerical` as appropriate. Numerics run only when needed;
   selecting a direction that requires disabled numerics is blocked.
5. Provision/review/test the trusted launcher and set `launcher_argv`, `launcher_sha256`
   and `data_sharing_approved`. No credentials in configuration.
6. Verify configured `build_argv` in the restricted builder. Default uses `latexmk` but
   this is not a claim it or all dependencies are available in your sandbox.

Defaults: two exploration rounds, two development rounds, at most two selected directions;
30 minutes/40 tools/8k output tokens per stage, 8 MiB event/log capture, 64 KiB final JSON,
200 MiB snapshot cap, USD 30 between-stage recorded-cost guard. `max_stage_retries`
controls automatic retries for transient stage failures before fail-closed.
Change limits before initialization.
The launcher enforces token/tools/CPU/memory/scratch limits; runner enforces time/captured
bytes and observes tool-start counts. Evidence file sizes are a sandbox quota responsibility.
No hard provider billing cap is promised. Incomplete usage blocks more automatic spending.

For the local MIT-Parley profile, some requested capabilities are approximated via
Pi built-ins (`bash`/`read`) rather than dedicated web/PDF tools. This is acceptable
for local iteration but weaker than the full launcher contract and may reduce reviewer
quality (especially cosmetics and source-search rigor).

## Initialize and inspect (no paid agents)

```bash
./workflow init --run-id paper-pilot-001 --config /path/to/verified-config.json
./workflow status --run-id paper-pilot-001
./workflow emit --run-id paper-pilot-001
```

`init` creates `active/RUN/` and a `runs/RUN` index. It freezes configuration, an implementation
fingerprint and a clean source snapshot including `Work-In-Progress/`,
`WINS-LatexInclusion/` and `skills/`. Stale top-level manuscript PDF, normal LaTeX build
products and hidden files are excluded; figure PDFs remain. Symlinks are rejected.
It also creates a disposable worktree. The live manuscript is NEVER the Writer target.
The first stage is a new clean baseline build, not a historic PDF.

`emit` produces a machine-readable job and, for an agent stage, its exact prompt/schema.
The job names current inputs with hashes and explicit permissions. It does not execute an agent.

## Execute to the next gate

```bash
./workflow run --run-id paper-pilot-001       # one stage
./workflow autorun --run-id paper-pilot-001   # until human gate, failure, or completion

# Alternatively initialize and run in one command:
./workflow full --run-id another-pilot --config /path/to/verified-config.json
```

Unlike v1, `full` DOES NOT mean unattended release. It stops at `research_gate` when a
shortlist is ready, and later at `release_gate`. Missing launcher/data approval stops
before any worker execution and leaves the current stage available for setup inspection.
The default checked-in configuration deliberately has neither enabled.

### Human research decision

Read `artifacts/researcher-rN.json` and `selection-rN.json`, cited evidence, assumptions
and proposed falsification tests. Then approve a subset of the shortlisted IDs:

```bash
./workflow approve-research --run-id paper-pilot-001 \
  --ids R1P1 --actor 'Your name' --note 'Develop this bound within the current assumptions'
./workflow autorun --run-id paper-pilot-001
```

Or skip research while retaining the writing track:

```bash
./workflow approve-research --run-id paper-pilot-001 \
  --skip --actor 'Your name' --note 'None of these directions justifies more compute'
./workflow autorun --run-id paper-pilot-001
```

The gate approves effort/scope, NOT the truth of the proposed claim. Final scientific
acceptance comes later. Pre-writing design/numerical rejection can also be explicitly
skipped; this cannot bypass failed final checks.

### Human release decision

After final verification, inspect:
- `artifacts/approved_bundle-r1.json`: exact accepted edits/claims/caveats/assets.
- `artifacts/manuscript.patch` and `scope_diff-r1.json`: full source diff and asset list.
- `build/final_build/normal/` and `highlight_disabled/`: actual new PDFs/logs.
- `final_text-r1.json`, `final_cosmetics-r1.json`, `final_science-r1.json`, `verifier-r1.json`.
- Deferred findings, rejected ideas and all verification warnings.

`status` prints the exact verified worktree hash. Release requires explicitly naming it:

```bash
./workflow approve-release --run-id paper-pilot-001 \
  --worktree-sha256 HASH_FROM_STATUS --actor 'Your name' \
  --note 'Reviewed this exact diff, PDFs, scientific checks and remaining warnings'
```

A successful release archives the verified worktree and its WINS/skill dependencies in
`AI-Versions/VN/`, plus the complete run under `VN/workflow/RUN/`. The run index follows
it. Live files changed after initialization are not archived as if approved. Existing
versions are not overwritten. No model may invoke this trusted host command. There is
no automatic merge into the live manuscript or publication.

## Structured artifacts and scientific quality

Each agent returns exactly one JSON object echoing protocol/run/stage/round/snapshot and
input hashes; final reports also bind to the revised worktree hash. Generated prompts
contain schema examples. Machine validation rejects unknown proposal/technique/finding
IDs, mismatched accepted statements/assumptions, stale evidence, duplicate IDs/JSON keys,
unsupported numerical acceptance and inconsistent decisions.

- `selection`: SELECT / RETRY / NONE. Select at most two candidates, not an all-or-nothing portfolio.
- `development`: SUPPORTED / UNRESOLVED per result; full proofs in evidence files.
- `design_review`: APPROVE / REJECT before numerical execution.
- `numerical`: PASS / FAIL with actual scripts/results/reproduction information.
- `evaluator`: ACCEPT / RETRY / NONE, with individual ACCEPT / REJECT assessments.
- Final checks: PASS / FAIL; a blocking finding cannot accompany PASS.

There are no numerical self-score acceptance thresholds. Novelty positioning needs checked
primary literature and explicit coverage limits. Correctness repairs need no novelty.
Schemas/hashes do NOT establish scientific truth: independent evidence review and human
judgment are indispensable. If no idea survives, the generated Writer bundle contains
no research additions. Existing correctness blockers can still prevent release.

Every retry gets new round-specific artifacts, with earlier rejected candidates and feedback
preserved. Once exploration or development caps are reached, the workflow returns to the
editorial track without approving speculative work. A later scientific review does not
waive unresolved original correctness defects.

## Manual external execution/import

For an approved external sandbox that does not yet implement the launcher interface:

1. `emit` the job/prompt first.
2. Execute it in the verified external environment, with the job's exact input snapshot,
   scopes, paths, model, budgets and output schema. Copy only declared artifacts back.
3. Import the final JSON with a human attestation:

```bash
./workflow record --run-id paper-pilot-001 --output /path/to/final.json \
  --actor 'Your name' --note 'Executed under tested isolation profile X; evidence checked' \
  --cost-usd 0.42
```

Agent imports require total external cost (all turns); deterministic build imports do not.
The runner validates the SAME contracts and hashes as automatic execution. `record` is a
trusted-human integration path, not proof of sandboxing or scientific correctness. Never
use synthetic test outputs for a real paper. No `--decision` override exists.

## Failures, resumability and historical runs

- Successful stage checkpoints can resume with `run`/`autorun` under the same frozen config
  and artifacts. Human gates are explicit checkpoints.
- Agent/build stages may auto-retry up to `limits.max_stage_retries` attempts before fail-closed.
  Each attempt is logged and costed separately in run usage.
- Process errors, timeout, excessive output, malformed final JSON and interrupted agent
  streams fail closed. Inspect logs, fix root cause, then resume the same run with:
  `./workflow resume-failed --run-id <id>`. The runner kills detached tool descendants
  on timeout/cancel; evaluator scratch checks are required to have finite work caps.
- If an interrupted agent leaves usage `complete: false`, `resume-failed` alone cannot
  authorize another paid stage: the between-stage cost guard fails closed. Obtain an
  auditable usage total and reconcile it through an approved process; do not replace
  missing costs with zero or assume the run is ready to autorun.
- If local workflow implementation changed after initialization, failed-run resume requires
  explicit human attestation: `resume-failed --adopt-implementation --actor ... --note ...`.
- Final FAIL stops at `human_gate`; resolve findings, then continue from explicit gates/approvals.
- Changing frozen config/source/evidence/worktree after validation invalidates the run.
  Prompts/config cannot drift mid-run.
- v1 runs remain inspectable by `status` and `cost`, but cannot resume/record/release under
  v2 semantics. Original artifacts are not silently rewritten or migrated.
- A per-run lock prevents concurrent CLI mutations. Human CLI access assumes a trusted host;
  it is not a multi-user authentication/authorization system.

## Cost reporting

```bash
./workflow cost --run-id paper-pilot-001
./workflow cost --all --csv /tmp/paper-workflow-costs.csv
```

Includes both active and archived runs. V2 sums completed-turn, reported nested-tool and
compaction usage; unknown/interrupted usage is visibly incomplete. Legacy totals retain
their recorded values and are marked legacy/unknown, not retroactively certified.

## Tests and first scientific pilot

```bash
python3 -m unittest discover -s docs/automation/tests -v
python3 -m py_compile docs/automation/workflow_*.py
bash -n workflow
```

All automated fixtures are synthetic and confined to temporary directories. They cover
research/skip/disabled/no-improvement paths, partial acceptance, numerical design gates,
writer scope, new-PDF checks, release hashes, stale evidence, stream/process failures,
usage, active/archive reports and legacy compatibility. No paid calls are made.

After real runtime provisioning, pilot one bottleneck and writing section, compare against
the old workflow under comparable budgets, and have a human score distinct useful ideas,
source accuracy, correctness defects found, verified improvements, meaning-preserving
writing quality, cost and elapsed time. Do not interpret orchestration tests as evidence
that the workflow already produces novel research.
