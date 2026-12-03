# 16.S893 slides vs. my paper workflow

Source of the course material: https://16s893-ai-for-engineering-research.github.io/class-repo/ (sessions 1 to 14).
Source of my workflow: `/Users/ufukkeskin/Project` (runner in `paper_workflow/runner.py`, prompts in `agents/prompts/`, config in `agent-workflow.json`, 93 Backlog tasks in `backlog/tasks/`).

## 1. Where the workflow already matches the course

| Course practice | What I have | Where to look |
|---|---|---|
| **Configure**: an agent as a system you understand | Five named roles, each with its own prompt, model, thinking level, and tool list | `agents/prompts/`, `agent-workflow.json`, `role_policy()` in `runner.py` |
| **Contain**: limit what a wrong tool call can do | One Nono sandbox profile per role. Auditor and Writer have no network. Writer works in an isolated copy of the manuscript | `paper_workflow/nono_launcher.py`, `role_policy()` |
| **Verify**: test what it makes | Auditor is a separate call that reviews every idea. Deterministic validators check schemas, byte caps and provenance hashes. Pinned Lean 4.19.0 certificates for policy-loss bounds. 126 offline tests pass (last recorded run, TASK-79) | `paper_workflow/tests/`, `formalization/` |
| **Reproduce**: record how it was made | Job file, prompt file and input hashes for every round. Checkpoints before each agent. Versioned Paper snapshots with SHA-256 (`AI-Versions/`) | `runs/<id>/jobs/`, `checkpoints/`, `docs/`, `AI-Versions/version.md` |
| **Budget**: know what it costs | $20 provider-cost cap and token caps per run. Cost shown per agent in the dashboard. Profiling mode (TASK-37) | `agent-workflow.json` limits, Research Desk |
| **Delegate**: decide where the hand-off stops | Three human decision points: initial gate, final gate, Veto. Writer cannot run before a final Accept | `review_workflow()` in `runner.py` |
| **Task decomposition**: one task, one acceptance criterion | 93 Backlog tasks, most with acceptance criteria and implementation notes | `backlog/tasks/` |
| **Externalised memory**: a fresh session gets files, not transcripts | Each agent gets only declared input files and a fresh call. Prior feedback goes in as a file (`Prior-Feedback.json`) | `role_policy()`, Correcter feedback path |
| **Skill vs tool vs script vs agent** | Deterministic work is a script or tool: `scout_retrieval.py` (DOI resolve + PDF check), the controller, the regex and schema validators. Judgement is an agent | `paper_workflow/scout_retrieval.py` |

## 2. What is missing (gaps against the course)

Ordered by how much they matter for research use.

1. **The manuscript can leave the machine through search.** Scout reads the manuscript (`role_policy`, A-Scout `read`), has `bash`, and has public-web network. Its search queries are built from manuscript topics. That covers the three legs the course calls the lethal trifecta (private data, untrusted content, outbound channel). Researcher and Correcter have the same combination when prior feedback exists. *Course: Sandboxing, Rule of Two.*
2. **No human reads the Writer's actual diff.** The human approves the proposal PDF. After final Accept, Writer edits, two builds, and publication run with no diff review. `dashboard.py` has no diff view. *Course: "Read everything" is the wrong extreme, but a diff at the publish step is the cheap middle. Session 13.*
3. **Reject records no reason.** `review_workflow()` takes `veto_comments` only. Only Veto takes comments. *Course: Ground rule 03, be radically transparent.*
4. **The Writer summary is the agent's claim, not evidence.** The version summaries (e.g. V7) say things like "controller-validated" in prose. Nothing ties each edit to an approved idea ID. *Course: "Evidence, not claims", session 13.*
5. **Example calculations are not recomputed.** The `example` category asks for a worked calculation. No script recomputes it. The numerical agent from the first design (`Agent-Allocations.md`, gpt-5.3-codex) was dropped in TASK-26. *Course: infrastructure and core code need an independent reference (session 6, golden and differential tests).*
6. **The locator check checks format, not content.** `_MAIN_MANUSCRIPT_LOCATOR_RE` only checks that `PDF p. N` or `Eq. (N)` appears in the text. Nothing checks that the page contains the claim. *Course: "Does the test fail without the change?" and "What would show this is wrong?"*
7. **One model family for every role.** All five agents run `gpt-6-luna` (`agent-workflow.json`). The Auditor is a separate call, but it is the same model with the same blind spots. The per-agent model choice (TASK-79) makes a change possible without new code. *Course: "The grader is not the worker", session 13.*
8. **No walkthrough or dev-log per run.** The course asks for `/walkthrough` on the last feature and a dev-log paragraph with the core contribution, one thing you cannot check yet, and how you will check it. My workflow has the raw records but no page that explains a run. *Course: sessions 13 and 15, "Show, not tell".*

## 3. What I can develop (features)

| # | Feature | What it does | Closes gap | Effort |
|---|---|---|---|---|
| F1 | **Approve queries before they leave** | Scout writes its queries offline. A human gate shows them, and only approved queries are sent. Same idea as "you approve the test" | 1 | Small: one new gate in `runner.py` |
| F2 | **Idea-to-diff traceability** | Every `\writerrevision` block must carry an idea ID. The controller rejects untagged edits and produces an idea-to-line table for review. Adds a `pdftotext` check that the cited page contains the linked claim | 2, 4, 6 | Medium |
| F3 | **Numerical check lane for examples** | For each `example` item, a sympy or numeric script recomputes the effective dimension and bound. It must match the agent's number within a stated tolerance, and the tolerance comes with a reason | 5 | Medium |
| F4 | **Cross-family audit** | Run the Auditor on a second model family for the same handoff. Log where the two disagree. Track disagreement rate per run | 7 | Small (config + report) |
| F5 | **Falsifier field and Reject reasons** | Each idea must state how it would be shown wrong. Reject needs a reason in the CLI and in the dashboard. Both go into the decision log | 3, and the falsifier part of 4 | Small |
| F6 | **Auto dev-log per run** | Build a page from run artifacts: prompts, accepted and rejected ideas with reasons, costs, diff summary, open questions. The course's walkthrough, for my own runs | 8 | Medium |

Recommended order: F1 (safety, small), F5 (small, transparency), F2 (largest payoff for trust), then F3 for the examples.

## 4. What I should not claim yet

- Lean certificates show only that the encoded statement holds. They do not show that the Lean statement matches the paper.
- The 126 offline tests check the plumbing (routing, gates, validators, budgets). They do not measure proposal quality. I have not measured how often the Auditor rejects a good idea.
- Seven versions are published (V1 to V7). I have not yet checked every Writer summary line by line against its diff.
- I did not compute success or failure rates across runs. The run folders are many, but their status files are not uniform, so any rate I quoted would be a guess. Don't present one.
