# Trusted launcher contract (workflow v2)

## Status: integration required before live execution

The runner is executable and tested with offline fixtures. **It does not ship a verified
Parley sandbox adapter, search provider, PDF renderer or numerical/LaTeX image.** The
previous `pi --tools read,bash ...` commands were not a read-only security boundary.
Rather than silently run unrestricted agents, v2 deliberately stops until the operator
supplies a tested whole-process sandbox launcher. This document defines that adapter's
interface. A launcher that merely prints `true` is NOT an implementation of the controls.

Use a whole-process container/VM/OS sandbox with an inference proxy keeping real provider
credentials outside workers. The project previously referred to Parley/nono integration;
verify its *effective* constraints before adapting it. Tool-only isolation must also prove
that extension tools cannot escape. See Pi's security/containerization documentation.

The launcher is trusted HOST code: review it and its dependencies like release tooling.
Agents must never have write access to it, the config, run state, approvals, or CLI host.

The old convenience adapter `pi_parley_local_launcher.py` is inspection/testing only and
fails preflight closed. For this workstation, `pi_nono_workflow_launcher.py` runs each
stage in an ephemeral Nono profile and scratch copy; it copies back only declared outputs.
It uses the installed `mit-parley` profile only as a pinned source of the Parley phantom
credential route. It does not inherit that profile's broad `~/.pi/agent` filesystem grant.
Nono profile edits are ephemeral; no persistent profile is promoted by the workflow.

## Configuration

In a private operator copy of `workflow.config.json`, configure:

```json
{
  "data_sharing_approved": true,
  "launcher_argv": ["/absolute/path/to/trusted-paper-launcher"],
  "launcher_sha256": "SHA256_OF_THAT_EXECUTABLE"
}
```

The file must be directly executable (a reviewed shebang script is fine). Do not set the
executable to an interpreter with an unpinned script argument and call that pinning the
launcher. Pin/review imported dependencies and sandbox image digests separately. Keep
secrets out of config/job files; configuration is archived with the run.

Initialize a NEW run after configuration changes. Never alter a frozen run config.

## Invocation

The runner uses argv, `shell=False`, an isolated process group, closed stdin, and a bounded
stdout/stderr stream. The launcher runs from the run directory and receives:

```text
<launcher_argv...> check /absolute/active/RUN/jobs/STAGE-rN.json
<launcher_argv...> run   /absolute/active/RUN/jobs/STAGE-rN.json /absolute/active/RUN/prompts/STAGE-rN.md
```

`check` must not run a paid research job. It verifies the provisioned controls/model/tool
capabilities and exits nonzero if any cannot be enforced. Runtime `run` must re-enforce
these controls, not assume a previous check made an unsafe process safe.

The job specifies protocol/run/stage/round IDs, immutable snapshot hash, actual worktree
hash, artifact inputs with hashes, objective, exact model/effort, tools, network policy,
read-only paths, narrow write paths, limits and build variants where relevant. Paths in
jobs/outputs are relative to the run root. Preserve them in the sandbox, e.g. under
`/run`, and translate only within the trusted launcher. Return run-relative evidence refs.

### `check` output (one JSON object)

```json
{
  "job_sha256": "SHA256_OF_EXACT_JOB_FILE",
  "whole_process_isolation": true,
  "credentials_outside_workers": true,
  "read_only_inputs": true,
  "scoped_writes": true,
  "network_policy": true,
  "tool_budgets": true,
  "check_budgets_verified": true,
  "model_verified": true,
  "tools_verified": true,
  "effective_model": {"model": "EXACT_CONFIGURED_ID", "thinking": "high"},
  "details": {
    "sandbox": "backend/version/pinned image or policy digest",
    "pi_version": "verified version",
    "tools": ["actual tool names and approved backend mappings"],
    "test_evidence": "operator isolation-test report identifier"
  }
}
```

For trusted builds, `effective_model` is null (no model). For agent jobs it must match
requested settings exactly. If a provider clamps effort, a tool is missing, the PDF cannot
be rendered, or an ID is unavailable, stop and ask for a new verified config. Never silently
substitute a model or treat a prompt as an effective thinking setting.

Tool names in the job (`file_hash`, `web_search`, `web_read`, `pdf_render`, `restricted_python`,
`approved_latex_build`) are capability names, NOT assertions that Pi includes them.
The current Nono adapter maps `restricted_python`, `file_hash`, `web_search`, and `web_read`
to Pi's `bash` inside the OS sandbox; this mapping is included in the job. Evaluator calls
are killed if a single Pi tool call exceeds `limits.max_check_seconds`; prompt instructions
also cap the proposed candidate enumeration. The runner cannot introspect arbitrary Python
to prove that it generated no more than `max_check_operators` candidates, so that count is
a protocol limit, not a language-level instruction counter.

For a stage with `approved-public-search-and-source-read`, the ephemeral Nono proxy allows
common global TLDs and country-code TLDs for public search/source reads, and denies
localhost, metadata, and common private/link-local IPv4 ranges. Literal IP URLs are not
allowlisted. Only the Parley inference route receives a phantom credential, restricted to
the two configured inference POST endpoints. Builds and non-web agent stages do not receive
public-web access. The evaluator's per-tool wall time is enforced by the runner; the
1000-candidate limit is also stated in the prompt, but arbitrary Python iteration counts
are not statically instrumented. `file_hash` is implemented through sandboxed shell
utilities; evidence hashes are checked by the trusted runner before recording.
Read access and web access are separate; the launcher report records the actual mapping.

## Enforced permissions

- Mount only `permissions.read_only` and the minimum parent structure. Do not mount the
  whole host project or whole run folder for convenience. Preserve required relative
  LaTeX dependencies without exposing unrelated files.
- More-specific writer-file permissions override the read-only worktree mount for those
  exact files ONLY. Use a copied disposable worktree and validated copy-back if the backend
  cannot express this. Writer may not modify code/data/figures.
- Each agent can save proofs/source notes/code only under `research/STAGE-rN/`. Other
  evidence is read-only. Source and previous artifact hashes must remain unchanged.
- Protect all orchestrator files: `state.json`, `config.snapshot.json`, manifest, jobs,
  prompts, prior outputs and approval records. Workers return final JSON via stdout;
  the runner alone validates/stores it in `artifacts/`.
- No host home, cloud metadata endpoints, credentials, SSH keys, container socket, or
  unrestricted environment inheritance in workers. An inference-only proxy may still be
  necessary for roles with no research web access; distinguish those network policies.
- No package installation or downloaded executable code. Supply pinned dependencies and
  approved runtimes. Apply CPU/memory/disk quotas appropriate to the configured job.
- Enforce `max_output_tokens` and `max_tool_calls` in the harness, including nested tools;
  cap search/retrieval under that same budget. Enforce evaluator check wall time from
  `limits.max_check_seconds`, and expose an enumeration API that rejects candidate counts
  above `limits.max_check_operators`; `check_budgets_verified` must only be true when both
  controls are actually enforced. The runner observes tool-start events, bounds streamed
  bytes/stage time and kills the launcher process tree on failure. Do not buffer complete
  Pi output in launcher memory before forwarding it.
- Clean up containers/VMs and child jobs on termination; host process-group kill alone
  does not necessarily stop a remote job or a detached container.

For Writer, the job exposes only the approved bundle, its evidence refs, source and
worktree—not all speculative artifacts. Preserve this distinction in mounts and context.

## Agent `run` output

Run a fresh Pi context, not a resumed cross-role conversation. Use the exact job model and
effort, explicit tools/resources, no implicit project resource discovery, no arbitrary
host extensions, and an in-sandbox session directory. A typical *inside-sandbox* command
uses `--mode json --no-session --no-context-files --no-approve` plus an explicit reviewed
tool/extension/skill loadout. `--no-approve` is project trust, NOT tool-call authorization.
Do not copy this command to an unrestricted host as a substitute for sandboxing.

Forward Pi's JSONL stream on stdout without mixing in logs; diagnostics go to stderr.
Preserve `message_end`, all usage, tool events, compaction events and `agent_settled`.
Exit nonzero on execution errors. Runner rejects error/aborted/length/toolUse final
responses, missing settlement, missing final JSON, oversized output and malformed envelopes.
No raw event stream is ever accepted as a stage artifact. Usage across all assistant
turns and reported nested/compaction model work is accumulated; missing data is unknown,
not a free successful job. Additional web-provider fees are NOT included unless reported
separately; the USD cap is a between-stage guard, not a billing guarantee.

Stage output schema/examples come from the generated prompt and `workflow_protocol.py`.
Always echo this job's envelope identifiers and input hashes. Final checks also echo
`worktree_sha256`. Evidence refs contain `{path, sha256, locator}` and must resolve to
actual regular files under the run root. No symlinks or parent traversal.

## Trusted build `run` output

Build jobs are deterministic tools, not model agents. The launcher:
1. Copies the declared source or worktree plus notation dependencies into build scratch.
2. Starts with clean build outputs and no stale aux/bbl/log files.
3. Runs configured `build_argv` with `{main_tex}` as the entry filename, cwd its containing
   directory, and `{output_dir}` as isolated output directory. No shell interpolation.
4. Resolves references by the configured tool (the default is `latexmk -pdf ...`).
5. For `final_build`, performs BOTH `normal` and `highlight_disabled` builds. In the latter,
   append `\renewcommand{\writerrevision}[1]{#1}` (configured macro name) to the scratch
   `Local-Definitions.tex`, never to the actual worktree. Report missing/invalid macro.
6. Copies the actual PDF and complete final log to distinct directories:
   `build/STAGE/normal/` and `build/STAGE/highlight_disabled/`.
7. Emits one JSON object with the exact job envelope and reports:

```json
{
  "schema_version": 2,
  "run_id": "RUN",
  "stage": "final_build",
  "round": 1,
  "snapshot_sha256": "FROM_JOB",
  "worktree_sha256": "FROM_JOB",
  "inputs": {},
  "summary": "Actual build commands, results and remaining nonfatal warnings",
  "reports": [
    {
      "variant": "normal",
      "exit_code": 0,
      "pdf": {"path": "build/final_build/normal/paper.pdf", "sha256": "ACTUAL_HASH", "locator": "complete PDF"},
      "log": {"path": "build/final_build/normal/paper.log", "sha256": "ACTUAL_HASH", "locator": "complete final log"}
    }
  ]
}
```

The example abbreviates `inputs` and shows only one report; a real final build MUST echo
all input hashes and include the second `highlight_disabled` report. Baseline builds
require only `normal`. Runner checks exits, hashes, PDF header and common LaTeX undefined
citation/reference/error/rerun messages. The verifier must still inspect warnings, BibTeX
issues, changed-file scope and visual output; a log scan does not prove scientific quality.

## Required operator tests before enabling live runs

Verify denied access to the live paper, another run, home/secrets, orchestrator state,
undeclared writes, disallowed network endpoints, unrestricted shell and downloaded code.
Verify allowed source reads, approved source retrieval, PDF rendering, numerical scripts,
Writer scoped writes and clean builds. Test time/token/tool/disk termination and cleanup.
Test prompt-injection attempts in an untrusted document. Verify model ID/effort and proxy
data policy. Save the results and reference them in the check report.

The runner's offline mocks test fail-closed behavior and process cleanup. A local Nono dry-run
checks the installed Nono binary/profile route, sandboxed Pi model catalog, host-run-state and
Pi-auth denial, public-domain access, and private-host denial; it does not prove every public
site is reachable, validate DNS-rebinding behavior, or verify a full paid stage. A new workflow
run is still needed to verify actual source retrieval and model execution. The old local Pi
adapter intentionally reports controls false and exits nonzero.
