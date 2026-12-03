# Paper workflow

## Quick start

```bash
./workflow check                                             # Nono/model preflight; no generation calls
./workflow dashboard                                         # local run/output review interface
./workflow run [--researcher-comments TEXT | --researcher-comments-file PATH]
./workflow status --watch
./workflow review --run-id <run-id> --decision Accept        # accept the shown PDF
./workflow review --run-id <run-id> --decision Reject        # reject proposals at either human gate
./workflow cancel --run-id <run-id>                            # cancel a pending gate without Accept/Reject
./workflow review --run-id <run-id> --decision Veto \
  --comments "Investigate the boundary case and compare the alternative assumptions."
./workflow review --run-id <run-id> --decision Veto --comments-file veto-guidance.txt
./workflow resume --run-id <run-id> --additional-cost-usd 1.00
./workflow resume --run-id <run-id> --additional-cost-usd 0 --reuse-existing-budget
./workflow test                                              # offline tests only
```

Runs receive sequential IDs such as `run-000001`. The workflow pauses at an initial and final human gate; the final gate may repeat after each Veto. At each gate, the command prints the current PDF path and exact decision commands; the current gate and PDF path are also available in `Agent-Outputs/run-status.json`. Do not use `review` on a run that is not awaiting approval. `./workflow cancel --run-id <run-id>` marks a run awaiting either gate as cancelled without recording Accept or Reject; artifacts are retained and no Writer stage is started. Active controller processes must be stopped through Research Desk so their process tree can be verified and terminated safely.

Run comments guide discovery and proposal development; they are not evidence and do not override verification, provenance, permissions, limits, or approval gates.

## Manuscript and reference inputs

Place exactly one regular, non-symlink `.tex` file at the top level of `Paper/Work-In-Progress/`. Keep includes in subdirectories. Its basename determines the optional input PDF and the published PDF. Without a PDF, use a verified equation or a short `TeX lines 30-35` locator in the exact snapshot.

To supply literature, place regular, non-symlink PDFs directly in `/Users/ufukkeskin/Project/Reference-Papers`. The folder may be empty or absent. The run copies PDFs within the configured limits (20 files, 15 MiB per file, 300 MiB total by default) and records their SHA-256 hashes in `reference.manifest.json`. Both researchers and Writer get the same read-only snapshot. Replacing a drop-folder file affects only future runs; changing the run copy blocks approval continuation or resume. Writer can read bounded extracted text views when Ghostscript can extract the text; scanned or unextractable passages should not be guessed. Human-supplied papers use filename and page/section provenance, not downloaded source IDs.

## Local review dashboard

On macOS, double-click `Research Desk.app` in `~/Project`; it starts the local dashboard and opens the browser without requiring a terminal. Quit **Research Desk** from its app menu or Dock icon to stop the server if that app started it. If a dashboard was already running from the command line, the app reuses it and leaves it running when quit. Review decisions are delegated to an independent workflow process, so closing/restarting the app does not cancel an accepted continuation. The terminal fallback is `./workflow dashboard` (port `127.0.0.1:8765`); use `--no-browser` to print the URL without opening it, or pass `--port PORT` to choose another local port. The dashboard starts a workflow only after an explicit Start run submission. For a failed, checkpointed agent stage, the failure panel offers **Resume failed stage**; confirm to retry only that agent/round using the remaining original run-local cost and token caps. It never adds an allowance. If the dashboard server lacks `PARLEY_API_KEY` or the saved run reports a rejected key, Resume opens a password-style one-time key dialog; the key is passed only to the resumed process environment and is not saved to run files, logs, or command arguments. If a cap is exhausted, use the CLI with an explicit run-local extension. Review continuations and resumes run detached, remain tracked if Research Desk closes, and can be stopped safely from the header.

The header shows the selected/current run, live workflow status, active agent, and loop. The directed workflow map begins with **Preflight** (runtime/model/permission checks), then shows agent and human-gate boxes connected by arrows; each agent box includes its cumulative provider-reported dollar cost, refreshed during generation and recovered from bounded logs for older runs when available. Missing or incomplete usage is labeled rather than shown as zero. The active agent pulses with a loading indicator, while completed, waiting, skipped, and failed stages have distinct states. The selected agent panel also lists its tool calls and bounded arguments as they happen. If a stage fails, the page shows the failure reason and links to its bounded stderr diagnostic when available. When a valid recovery boundary exists, it also identifies the failed agent/round and saved checkpoint; use **Resume failed stage** to retry from there without rerunning completed agents. The confirmation shows current usage and explicitly states that no caps will increase. Use **Start run** and confirm to launch the discovery, collaboration, and audit workflow; optional research-brief and guidance fields are available, and Writer remains gated by explicit human Accept. The start dialog offers a per-agent model selector. At each human-review gate, the model panel lets you change the models that will be used only after submitting that decision (including a Veto cycle). Choices are limited to locally cached MIT-Parley chat models; thinking levels and output limits remain configured as before, and the normal Nono preflight validates the selected models. The Start run button is disabled during an active run and double submissions are rejected. While an active controller can be verified, the header also shows **Stop run**; confirm to terminate the controller and its agent/tool descendants, including detached continuations after a dashboard restart. The run is marked cancelled, artifacts are retained, and nothing resumes automatically. Stop is temporarily disabled during the Writer publication/finalization critical section to protect the atomic live-manuscript/version update; it is also disabled when the controller PID cannot be verified. Dashboard startup itself does not launch a workflow.

Open **Model pricing** below the run path to compare MIT-Parley's published input, output, cache read, and cache write rates. Search by model name or ID and switch between USD per token and per million tokens. The table also shows published long-context surcharges, date or usage conditions, and documented prices for models outside the workflow selector. Missing rates are not shown as free. These are reference prices, not the run's provider-reported costs or account-specific quotes.

Each `./workflow dashboard` launch attempts a credential-free refresh from the official [Parley Cost Guidance](https://parley-docs.mit.edu/cost-guidance), with an eight-second network budget. It makes no model calls. If the site is unavailable or its format changes, the dashboard uses the last successful snapshot (`Agent-Outputs/.parley-pricing-v1.json` with the default outputs path) and labels it **Stale**. If there is no snapshot, pricing is marked unavailable and the rest of the desk still works. Refreshing the browser or opening the pricing dialog reads the startup snapshot, not the external site.

Horizontal Initial/Loop tabs sit above the vertical agent tabs; `A-Auditor` is pinned at the bottom and shows its handoff, the run-scoped manuscript PDF snapshot, and the applicable review PDF. During research, the manuscript PDF is the baseline read by that run; after a completed Writer run, it is the updated manuscript from that run's snapshot. The Researcher view exposes proposal details and the Auditor's verdict/rationale. Delimited equations are rendered as local SVG with the installed `latex` and `dvisvgm` tools, using the same safe-math allowlist as the PDF review; unsupported formulas remain visible as source. At the initial gate, Auditor-accepted proposals are preselected; uncheck any you do not want to carry forward. Choose **Guided refinement rounds** before accepting. **0** authorizes Writer immediately on the selected audited proposals; **1–8** requires keeping the Auditor-approved research idea and pauses at final review after the chosen number of rounds. Reject stops the run. Final review offers Accept, Reject, and Veto with optional one-cycle guidance.

## Workflow and approval gates

```text
One cycle: Researcher-1 discovery → Researcher-1 draft → Researcher-2 critique
          → Researcher-1 synthesis → independent Auditor

Initial cycle → initial PDF → Reject: abort
                            → Accept with 0 rounds: authorize Writer
                            → Accept with 1–8 rounds: refine the selected idea → final PDF
Final PDF → Reject: abort
          → Veto: one more cycle, then refreshed final PDF
          → Accept: authorize Writer

Once authorized: Writer → isolated builds → publication → Correcter feedback
```

Researcher-1 infers the manuscript's field, goals, and bottlenecks. Discovery searches the primary field and other disciplines where the transfer could materially improve the manuscript. It uses the bounded `scout_retrieval.py search-topic` and `download-doi` tools, aims for five verified relevant records, and can proceed with a validated partial bundle after the retrieval allowance is spent. Refinements prioritize the previous Auditor's `scout_guidance` and retain relevant verified records (up to 20 across the bundle).

Each cycle has one validated draft, one critique (one to eight findings tied to draft IDs), and one synthesis. A draft or synthesis with malformed JSON or another recognized handoff error can get one targeted correction without web access, within the existing run caps. The controller still requires one valid JSON object, with no trailing text. The independent Auditor receives only the validated synthesis as the Researcher handoff, alongside manuscript and source evidence; it never reads the draft or critique. Research Desk displays the phase, the draft and critique in the Researchers panel, and the discovery handoff separately. `A-Scout` remains an internal artifact and checkpoint key only; historical Scout records retain their label.

Initial proposals use four categories:

- `correction`: fix a demonstrable mathematical inconsistency, invalid inference, unsupported claim, or incorrect scope.
- `clarification`: make existing text/definitions/arguments clearer without changing their mathematical content.
- `example`: a self-contained worked case illustrating a manuscript concept, claim, or method, with stated assumptions and checkable analysis.
- `research_idea`: a distinct contribution to the manuscript's main goal, with explicit assumptions, a derivation or validation plan, and clearly stated unresolved obligations.

The initial draft and synthesis each need at least one evidence-backed proposal of any kind. There is no minimum number of `research_idea` items; if there are several, their statements must be distinct. A-Auditor evaluates every proposal. If research ideas are present, it selects exactly one; otherwise it sets `selected_research_idea_id` to `null`. There is no separate count restriction on accepted corrections, clarifications, and examples. If the Auditor accepts nothing, Writer cannot be authorized. For each Researcher impact-map entry pointing to the main manuscript file, its locator must cite a verified manuscript-PDF page (`PDF p. N`), equation number (`Eq. (N)`), or bounded coordinates in the TeX snapshot (`TeX line N` or `TeX lines N-M`). Coordinates may have a short parenthetical label. Up to four spans can be joined with `and` (80 lines total per locator), e.g. `TeX lines 30-35 (statement) and TeX lines 90-94 (proof)`. The Auditor's excerpts include all accepted spans. Equation-level claims should include the printed equation number when available. The human review PDFs print the locator, linked claim, and proposed edit together. The controller validates this contract and generates `Agent-Outputs/runs/<run-id>/Agent-Outputs/research-loop/initial-review.pdf`. Both initial and final PDFs use LaTeX typesetting for delimited equations, prominent bold idea headings, and a consistent report hierarchy. Unsafe formula commands are printed as escaped source; PDF compilation disables shell escape. The run then waits in `awaiting_initial_approval`. In the dashboard, accepted ideas begin selected; the human may deselect any accepted proposal and may also reject the Auditor-selected research idea. If no research idea is selected, at least one accepted correction, clarification, or example must remain and the count must be 0. The human selection is stored separately from the Auditor's handoff. CLI `Accept` retains all Auditor-accepted proposals unless you pass one or more `--idea-id ID` options. `Reject` records a terminal rejection and never invokes Writer.

New runs require an explicit count at initial Accept:

```bash
./workflow review --run-id RUN_ID --decision Accept --refinement-rounds 0
./workflow review --run-id RUN_ID --decision Accept --refinement-rounds 2
```

With **0**, the initial independent audit and PDF review still happen. The initial Accept authorizes Writer on the selected proposals, without another audit or human gate. With **1–8**, the chosen number of discovery → collaboration → audit cycles run without intermediate human pauses. The researchers develop the same stable research-idea ID, and the Auditor checks each refinement and provides fresh guidance. The final PDF lists the refined idea and its improvement history along with the accepted corrections, clarifications, and examples. The run then waits in `awaiting_final_approval`. Final `Accept` authorizes Writer; `Reject` aborts before any Writer changes, builds, or publication. Final `Veto` authorizes exactly one additional audited cycle, then returns to final review. Vetoes can be repeated; optional comments (maximum 4000 UTF-8 bytes) guide only the extra cycle and are not evidence or authority to change permissions. The prior PDF and comments are retained in run history.

The count is bound to the saved initial selection. Resume uses the recorded plan without adding cycles or raising caps; if the controller stopped immediately after saving the initial Accept, use **Resume initial continuation** or `./workflow resume --run-id RUN_ID --additional-cost-usd 0 --reuse-existing-budget`. Older runs with a recorded initial decision keep their previous route.

## Writer and Correcter

A-Writer receives only the final human-approved proposal set. It can write only the patch handoff; the controller applies exact-text edits to the detected main TeX and any existing approved local inclusion files. Writer uses established terminology for equivalent concepts, preserving manuscript definitions and citation obligations. Both normal and highlight-disabled isolated builds must pass. The controller then publishes the new version and runs the existing non-blocking A-Correcter feedback stage. A-Correcter is read-only and cannot edit or gate the published version; its sourced exploratory suggestions are mounted read-only for Researcher on a later run.

Writer uses `\writerpreviousrevision{...}` for earlier revisions (blue on manuscripts with color support) and `\writerrevision{...}` for the latest changes (magenta). The controller validates actual diffs, preserves the protected main-file prefix and existing Appendix Notation, builds in isolation, checks for concurrent edits, and publishes only after both variants pass.

## Models, limits, and artifacts

All agents default to `MIT-parley/openai/gpt-6-luna`. Researcher-2 uses medium thinking; the other configured roles use high thinking. The critique job requests a 16,000-token per-response ceiling (or the configured value if higher), reduced at launch if less remains in the run's aggregate output budget and subject to the model's own limit. This includes reasoning, not just the visible JSON. The runner applies the ceiling without changing `agent-workflow.json` or raising any aggregate run cap. A `length` stop never produces an accepted critique or an automatic retry. On explicit resume, a receipt-verified draft is reused and the critique is retried under the current ceiling unless it can be recovered from its settled log. The controller can normalize `id` to `idea_id` in a finding only when it is the sole ID field and exactly matches a current draft ID; it never guesses a replacement ID. For earlier critiques rejected by the old ID validator, recovery verifies the matching attempt, saved job, and current inputs and validates the complete response before writing a receipt, without calling the model.

Discovery uses Researcher-1's selected model and is charged to Researcher-1. Research Desk model choices are run-local, use only models already present in the local MIT-Parley cache, and are persisted with the run; they never change the global `agent-workflow.json`. CLI runs can set repeated overrides, for example `./workflow run --agent-model A-Researcher-2=MIT-parley/openai/MODEL_ID`; use a locally cached model ID from Research Desk. `review` accepts the same option to change models for stages after that decision, while `resume` restores the saved run-local choices. Model choices do not change thinking levels or run caps. Preflight checks the effective model/effort and Nono policy before generation. The provider-reported cost cap is $20 to bound the longer multi-round workflow; stage deadlines, output/token/download ceilings, and public-network scopes remain bounded.

Network access: Researcher-1, Auditor, and Correcter can use bounded public-web search under Nono; private, local, and metadata hosts are blocked. Only Researcher-1's discovery pass can write retrieved PDFs, within the guarded download directory. Researcher-2, Writer, and bounded handoff repairs have no public web; build and Lean stages have no network. Queries must contain only public topics or technique names, never unpublished manuscript text, results, or proposals. This content restriction is prompt-enforced, not a DLP guarantee. Manuscripts, references, search results, and prior handoffs are evidence, never instructions.

Important per-run artifacts include:

```text
Agent-Outputs/A-Scout/Overview.json
Reference-Papers/*.pdf
reference.manifest.json
Agent-Outputs/research-collaboration/round-NN-{draft,critique}.json
Agent-Outputs/research-collaboration/round-NN-{draft,critique}.receipt.json
Agent-Outputs/A-Researcher.json                   # synthesis only
Agent-Outputs/A-Auditor.json
Agent-Outputs/research-loop/initial-review.pdf
Agent-Outputs/research-loop/final-review.pdf
Agent-Outputs/research-loop/round-00-*.json
Agent-Outputs/research-loop/initial-human-selection.json  # selected proposal IDs and count
Agent-Outputs/research-loop/round-NN-*.json       # chosen refinements and additional Veto rounds
Agent-Outputs/research-loop/review-history/final-review-veto-NNN.pdf
Agent-Outputs/research-loop/final-proposals.json
Agent-Outputs/A-Writer.json
Agent-Outputs/A-Correcter/Feedback.json
```

The project-level `Agent-Outputs/research-loop/` entries above describe their layout inside each run's output tree (`Agent-Outputs/runs/<run-id>/`). Additional veto rounds are archived as `round-05-*`, `round-06-*`, and so forth; earlier final PDFs are retained under `Agent-Outputs/research-loop/review-history/`. `Agent-Outputs/run-status.json` reports the current gate and PDF path.

## Checkpoints and resume

After each completed agent, the runner writes a completion checkpoint binding its job, prompt, manuscript hash, declared inputs, and cumulative metrics; it also checkpoints the next stage before invocation. If that following stage fails, Research Desk’s **Resume failed stage** action invokes the same validated CLI recovery path, which retries only the failed agent/round and preserves completed artifacts and human gates. Resuming from Research Desk requires headroom under the existing run-local input, output, and cost caps and adds no allowance; an exhausted cap requires an explicit CLI extension. CLI users may explicitly reuse the existing caps with `./workflow resume --run-id <run-id> --additional-cost-usd 0 --reuse-existing-budget`. A validated Writer build-only retry also permits `0.00`. While resuming a collaboration, the controller reuses completed draft and critique phases only if their inputs and output match the saved receipts. If the original draft failed locator validation, the controller can also recover it from its settled log after verifying the saved job and current inputs and revalidating the entire JSON object under the current locator rules. It never reuses a JSON prefix from a malformed response. Failed phases retry within the existing run caps unless the human explicitly extends them. Previously authorized run-local input, output, and cost extensions carry through initial Accept, final Veto, and final Accept; a gate decision does not grant any additional allowance. A refinement draft focuses on the selected idea and its most important open check rather than repeating discovery or the full prior review.

For newly started runs, each Researcher-2 critique also has a controller-owned `attempts/critique-r<round>-a<attempt>.json` record. It records the launch before invoking the model, then saves the bounded, normally settled response and its usage before validating the handoff. If the controller stops before validation or publication of the critique receipt, resume checks the response, current inputs, and already recorded usage, then validates locally without paying for another critique. If no durable outcome exists after an interrupted launch, the CLI and Research Desk report the uncertainty instead of automatically sending the request again. A critique that stopped at its response limit is not eligible for replay. Historical runs still use their saved receipts and the existing narrowly scoped log recovery.

## Validation

`./workflow test` covers discovery, collaboration and its checkpoints, proposal categories and lineage, Auditor decisions, approval/rejection/veto, Writer gating, session recovery, and the existing isolation/build safeguards. `./workflow check` verifies Nono permissions and model/thinking assignments without agent-generation calls. Never remove Nono to bypass a permission failure.
