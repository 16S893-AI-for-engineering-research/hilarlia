# Workflow v2 quick commands

See [full guide](WORKFLOW-AUTOMATION.md) and [required launcher integration](LAUNCHER-CONTRACT.md).
The checked-in config intentionally blocks live execution until sandbox/tool/model and
data-handling prerequisites are verified. These commands never grant implicit release.

```bash
# Safe preparation (no paid agents)
./workflow init --run-id pilot-001 --config /path/to/verified-config.json

# Local Nono + MIT-Parley profile. The per-stage adapter uses a scratch workspace,
# denies Pi auth.json/run-state access, and scopes Parley credentials to inference.
./workflow init --run-id parley-nono-001 \
  --config docs/automation/workflow.config.parley-local.json
./workflow emit --run-id pilot-001
./workflow status --run-id pilot-001
./workflow watch --run-id pilot-001
# One-shot watch snapshot (for scripts)
./workflow watch --run-id pilot-001 --once

# Execute after real sandbox setup
./workflow run --run-id pilot-001
./workflow autorun --run-id pilot-001

# If local workflow code changed after run init, adopt hash with human attestation
./workflow adopt-implementation --run-id pilot-001 \
  --actor 'Your name' --note 'Acknowledge local workflow code update'

# If a run fails closed, resume from failed_stage (same run-id, no re-init)
./workflow resume-failed --run-id pilot-001
# Or combine failed-run resume with implementation adoption
./workflow resume-failed --run-id pilot-001 --adopt-implementation \
  --actor 'Your name' --note 'Resume after local workflow bugfix'
# For an interrupted attempt, verify its total against provider billing first;
# then reconcile that exact incomplete usage key before resuming paid work.
./workflow reconcile-usage --run-id pilot-001 --attempt evaluator-r1-a2 \
  --cost-usd 0.42 --actor 'Your name' --note 'Matched provider billing record XYZ'
./workflow autorun --run-id pilot-001

# At research_gate: approve only shortlisted IDs, or --skip instead of --ids
./workflow approve-research --run-id pilot-001 --ids R1P1 \
  --actor 'Your name' --note 'Approved this research direction and test budget'
./workflow autorun --run-id pilot-001

# At release_gate: review actual diff/PDF/evidence first; hash printed by status
./workflow approve-release --run-id pilot-001 --worktree-sha256 EXACT_HASH \
  --actor 'Your name' --note 'Reviewed this exact verified worktree'

./workflow cost --run-id pilot-001
./workflow cost --all --csv /tmp/workflow-costs.csv
./workflow help

# Offline synthetic tests only
python3 -m unittest discover -s docs/automation/tests -v
```

`full --run-id ID --config FILE` combines init + autorun **to the next gate**, not
unattended publication. No `--decision accept/go` overrides. Old runs support status/cost
only. Writer edits a disposable run worktree; archival never copies unreviewed live files.

The checked-in local Nono config keeps `data_sharing_approved` false by default. Set it
only for a run the human has explicitly approved. Evaluator tool-call wall time is enforced
by the runner; candidate enumeration count remains a prompt/protocol ceiling, not a static
Python instruction counter. Reconcile incomplete costs only from actual billing data; never
guess at unknown spend. See `LAUNCHER-CONTRACT.md` for Nono policy boundaries.
