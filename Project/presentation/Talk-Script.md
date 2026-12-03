# Talk script: agent workflow for a research paper

15 talk slides, about 18 minutes, followed by 25 reference appendix slides.
Reference appendix slides are for lookup and are not included in the live-talk timing.

## Slide 1: Title  (~0.25 min)

Hi, everyone. I’ll walk through the workflow I’ve been building to help revise my research paper. I’ll show how it works, where the agents fit, and what I still want to improve.

## Slide 2: Research, approval, and writing  (~1 min)

I’ve split the workflow into research and writing. First, the agents find papers and turn them into proposals for my quantum decision-process paper. I review those proposals: I can drop an accepted idea, or veto the direction and send the team back for another round. Rejecting the run stops it altogether. Writing starts only after I accept the final set of proposals. Writer then prepares changes in a copy of the manuscript. After that version is published, Correcter can suggest things to consider next time. Keeping the two stages separate gives me a chance to check the mathematical claims before they make it into the paper.

## Slide 3: The agents in each part of the workflow  (~1.5 min)

There are three agents in the research stage. Scout finds and checks papers, Researcher uses the brief and evidence to develop proposals, and Auditor reviews them independently. If I keep an idea, it goes through three refinement rounds. In the writing stage, Writer prepares a patch, and Correcter can offer suggestions after publication. The important hand-off is my decision: I can accept, reject, or send the proposal back for another cycle. The workflow stops for my review at each gate; the agents can’t publish changes by themselves.

## Slide 4: From a research proposal to a paper revision  (~1.5 min)

The first pass runs through Scout, Researcher, and Auditor. I get a PDF with the proposals and the Auditor’s decisions. At this first gate, I can stop the run or remove proposals the Auditor accepted; I can’t bring back one the Auditor rejected. Any idea I keep goes through three refinement rounds, with its identity carried through each one. At the final gate, I can accept, reject, or veto and leave comments. A veto sends the team through one more guided round. Writer only starts after I accept. It works in an isolated copy and returns a patch; the controller applies that patch, builds both manuscript versions, and publishes. Correcter runs afterward, but can’t change or hold up the published version.

## Slide 5: Problems, fixes, and verification by agent  (~2 min)

This is the one slide about what went wrong and how I check each agent now. Scout: retrieval was the least reliable part. Its fields were nested in an envelope, it wrote result instead of outcome, and one round made 63 near-duplicate searches and timed out. The controller now stamps the handoff, search and download are cached scripts, and each stage is capped at eight searches. Downloads must match the PDF header and title, and the controller checks metadata and hashes. What isn't checked is whether a source is relevant. Researcher: mostly contract problems. An idea had no impact map, a current Scout source was reported as already read, locators named sections rather than pages, and the notation drifted. Now every idea needs an impact map, source IDs are checked against the registry, main-file locators need a page or equation number, and it reads the whole Paper folder with a notation skill. A locator proves a page is named, not that it supports the claim. Auditor: blank improvement text killed a run that had finished its analysis. Now there's a non-inventive fallback and resume reuses the saved reply, so nothing is billed twice. Its checks are structural: every idea decided once, exactly one research idea chosen, and then my review at the gate. It shares a model family with Researcher. Writer: a good result was lost to a LaTeX failure, so there's a build-only resume. Edits inside macro bodies weren't marked, so the prompt now says how. A patch is rejected whole if any match is ambiguous, protected text must be unchanged, and both builds must pass. The gap is that no human reads the final diff. Correcter: it began as a manual tool that rewrote a copy and judged novelty. It's now advisory after every Writer version, and a failure never undoes a version. Its output is checked for structure and sources; the three-search limit is only in its prompt.

## Slide 6: Access by agent  (~1.5 min)

This grid shows the access limits Nono enforces for each role. Researcher and Auditor now have bounded, public-only web access: Researcher gets up to six search calls and Auditor up to four, for focused topic lookups and public metadata or abstract pages. Private and local hosts are blocked, and these roles cannot download PDFs or write files. Scout and Correcter also have public-web access under their own role-specific limits; Scout is the only role that retrieves papers. Writer stays offline and returns a patch, and the controller applies changes only to approved manuscript files. Nono routes the Parley credential, so it isn’t sitting in the worker’s project directory.

## Slide 7: Tools, skills, and limits by agent  (~1.25 min)

These cards separate instructions, tools, and limits. The writing and citation skills are guidance loaded for the relevant tasks, not tools the agents can run. Scout searches Crossref, OpenAlex, and arXiv, then downloads DOI-linked papers and checks the PDFs; Ghostscript extracts text for review. Researcher and Auditor also have bounded public-web lookup for short topic searches and public metadata or abstract pages: six calls for Researcher and four for Auditor. They cannot download papers, and private and local hosts are blocked. The controller sets these role-specific limits. Along the bottom are the controller’s own jobs: launch workers in Nono, validate schemas and hashes, check Lean certificates offline, build the paper, and make review PDFs. That’s all regular code. I try to use agents where research or judgment is needed, and scripts where the work can be done reliably by fixed rules.

## Slide 8: Where files live in Project/  (~0.75 min)

Here’s the quick map of the project. The role-specific instructions live in `agents/prompts/`, with shared writing and citation guidance in `skills/`. Most of the code is in `paper_workflow/`: the runner coordinates the stages, retrieval code checks papers, and Nono starts workers in sandboxes. The dashboard and review-PDF tools are there to support my decisions. `Paper/` holds the manuscript, and `formalization/` holds the Lean work. Run artifacts, published versions, and task history are kept separately.

## Slide 9: Folder structure: where each part lives  (~1 min)

This is the same project as a folder tree, colour-coded by what each part does. Instructions are in coral: the config file with models and limits, and one prompt file per role in `agents/prompts/`. Skills are in purple: the shared writing and citation guidance, plus the BetterBibTeX preferences. Tools are in teal: everything in `paper_workflow/`, including the runner, the retrieval code, the Nono launcher, the dashboard, and the tests. Outputs are in ochre: every run gets its own folder with jobs, checkpoints, logs, and builds, and the versions I publish are saved under `AI-Versions/`. The manuscript and the Lean work sit alongside these as inputs.

## Slide 10: Workflow development timeline  (~0.75 min)

The backlog shows how the design evolved. I started with seven roles, each in its own sandbox. By October 18, that setup had become slow and brittle, so I cut it down to a smaller workflow. Two days later I removed the novelty screen because it could block every candidate before one reached Researcher or Writer. On October 23, I separated proposal review from manuscript editing and added human approval gates. Later, I added Lean checks, the Research Desk, and the option to choose a model for each run.

## Slide 11: Implementation problems and changes  (~1.5 min)

A few real failures drove these changes. Once, Scout put required fields inside an `envelope` object, but the controller expected them at the top level. In another response, it used `result` instead of the required `outcome`, and the error message didn’t make the mismatch clear. Researcher also reported a source from the current run as if it had come from the existing index, so the controller now checks source IDs against the registry. We also had a raw event stream mistaken for a finished handoff, a scratch calculation that ballooned to about two million candidates, and a run that lost completed work when it hit its budget. I tightened handoff validation, bounded the calculation, and added checkpoints so a run can resume. There are regression tests for these cases now.

## Slide 12: Course practices in the workflow  (~1 min)

Here I’ve mapped six of the course practices onto what I’ve built. The roles and prompts are configuration; Nono provides containment; and schema checks, the Auditor, and optional Lean certificates help with verification. Job files, hashes, checkpoints, and version snapshots make runs easier to reproduce. There are also cost and token limits, and the approval gates mark where I hand work to the agents and where I take responsibility. One important caveat: Lean can verify the formal statement I encoded, but it can’t tell me whether that statement captures what the manuscript actually claims.

## Slide 13: Current limitations  (~1.5 min)

The web-exposure risk is shared by Scout, Researcher, Auditor, and Correcter, although their scopes differ. Researcher and Auditor can make a small, bounded number of public searches and read public metadata or abstracts; they cannot download PDFs. Scout handles source retrieval, and Correcter has its own limited access. Nono blocks private and local hosts, but agents still process untrusted web content while reading project material. I also have some gaps in the review process. No one checks the manuscript diff before publication, and a rejection doesn’t have to include a reason. The locator check confirms that a page or equation is named, not that it supports the claim. Worked examples aren’t recalculated independently. Finally, all roles default to one model family. I can select another model, but I haven’t tested whether that would reduce shared errors.

## Slide 14: Possible next steps  (~1.5 min)

The first thing I’d like to add is a review step for Scout’s search queries, before they go out to the web. I’d also like to record why I reject a proposal and ask each one to say what evidence could prove it wrong. A bigger job is linking every approved idea to the exact edits it leads to, and checking that cited pages actually support the linked claims. A small script could recalculate the worked examples. Later, I could compare audits from different model families and generate a short run log from the saved artifacts. These are ideas for next steps, not features I’ve already built.

## Slide 15: Limitations and questions  (~1 min)

I’ve tested the workflow itself offline, but I haven’t measured whether its research proposals improve the paper or how often the Auditor rejects a good idea. Lean certificates also don’t tell me whether the theorem I encoded matches the paper. I’d value your advice on three questions: Which gap should I tackle first? Where would a human review of the manuscript diff be most useful? And would an audit from a second model give us genuinely independent evidence? Thanks.

## Slide 16: Paper-writing  (~0 min)

Paper-writing guidance shapes Writer revisions and Correcter feedback, but is not itself executable. It asks for concise proofs, structured contributions, paper-consistent notation, and clear revision colors. It is loaded when writing or reviewing manuscript prose.

## Slide 17: Paper-citation  (~0 min)

The citation skill prefers a peer-reviewed journal version when one exists and directs BetterBibTeX to create the entry. It is read-only guidance; the actual bibliography entry is a manuscript patch applied by the controller.

## Slide 18: Notation  (~0 min)

Notation guidance is read before mathematical claims are drafted. It directs both research roles to existing macros and concise proofs; controller validation checks schema and locators, not the mathematical truth of every statement.

## Slide 19: Analytic plotting  (~0 min)

The analytic-plot file is a reusable style specification, not an active agent capability. Use it for data or function plots, with a visible box, appropriately scaled axes, and matching label sizes.

## Slide 20: Conceptual-figure design  (~0 min)

The concept-plot rules are separate from analytic plotting: they govern hierarchy, arrows, palette, and accessibility. They should be loaded explicitly for a conceptual-figure task.

## Slide 21: Skill template (inactive)  (~0 min)

The repository includes a generic skill template, but its description and body remain placeholders. No agent mounts it, so it has no operational effect on paper runs.

## Slide 22: read  (~0 min)

Read is the basic observation tool in the agent sandbox. File availability comes from the workflow job allowlist, not from a global project mount, and reference packets remain subject to per-file size constraints.

## Slide 23: grep  (~0 min)

Grep supports focused lookup but is not evidence verification by itself. Researcher and Auditor must still inspect the relevant source; the controller later validates handoff structure and manuscript locators.

## Slide 24: bash  (~0 min)

Bash is a capability, not unrestricted host access. The runner sets role policy and budgets; Nono enforces filesystem and network boundaries. Writer is kept out of shell editing loops.

## Slide 25: find  (~0 min)

Find helps discover files but cannot expand a role's allowed paths. It is available to Scout and Writer for bounded workspace navigation.

## Slide 26: ls  (~0 min)

Ls shows only the disposable workspace view. It does not grant access to other project folders, and output imports remain controller-limited.

## Slide 27: write  (~0 min)

The same write tool has different scoped targets per role: Scout's paper store and Writer's patch JSON. The trusted controller validates the patch before changing Paper.

## Slide 28: Topic search  (~0 min)

Topic search is the one permitted lookup route: Scout uses it before verified downloads, while Researcher/Auditor can read public metadata and abstracts but cannot download. Correcter's prompt says up to three searches; that limit is prompt-guided rather than represented in ROLE_SEARCH_CALL_BUDGETS.

## Slide 29: DOI download and PDF verification  (~0 min)

Scout first searches, then explicitly selects a DOI for download. The script caps file sizes and download counts and returns verified metadata and a local path; other roles are barred from downloading.

## Slide 30: Ghostscript PDF text extraction  (~0 min)

Ghostscript is the local PDF text-extraction tool. Scout targets relevant pages and reads the output; it does not rewrite PDFs or leave scratch text files.

## Slide 31: Workflow runner  (~0 min)

The runner is the state-machine controller, not an LLM. It calls Scout through Auditor before human approval and only releases accepted proposals to Writer after the final gate.

## Slide 32: Nono sandbox launcher  (~0 min)

Nono is the containment boundary around model calls and deterministic jobs. Role permissions are copied from the saved job; credentials stay outside the worker-visible project tree.

## Slide 33: Schema and provenance validation  (~0 min)

This validation layer turns structured agent output into a checked handoff. It enforces shape and provenance contracts, but it does not prove the scientific correctness of an agent's theorem.

## Slide 34: A-Auditor evidence packets  (~0 min)

Evidence packets keep Auditor evaluation focused and auditable. The controller prepares and hashes the evidence; Auditor reads the declared pieces and returns decisions and guidance.

## Slide 35: Writer patch application  (~0 min)

Patch mode separates scholarly drafting from filesystem mutation. Writer cannot directly edit Paper; controller application is rejected atomically if any source match is ambiguous or unsafe.

## Slide 36: Lean certificate verifier  (~0 min)

A passing check proves only the encoded Lean statement under its assumptions, not that it captures the manuscript's mathematical meaning. The controller verifies it offline and hashes the report.

## Slide 37: LaTeX build and publication  (~0 min)

The paper is built twice in isolation so highlight markup cannot hide a failure. Both PDFs must pass before the controller updates the live Paper and saves an AI-Versions snapshot.

## Slide 38: Human review PDFs  (~0 min)

These are approval artifacts, not agent-generated documents. They collect linked claims, edits, decisions, locators, caveats, and selected research history to support the human gate.

## Slide 39: Checkpoint and resume  (~0 min)

Resume restores a validated failed stage and keeps earlier outputs intact. It does not accept a review gate or extend budgets by itself; original caps and hash checks remain in force.

## Slide 40: Research Desk dashboard  (~0 min)

Research Desk is the operator interface for the same controller state machine. It is not a second workflow engine: approvals and resumes still pass through runner validation.
