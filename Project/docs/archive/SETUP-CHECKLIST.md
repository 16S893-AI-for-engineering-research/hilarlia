# Subagent Setup Checklist

Use this checklist to prepare and launch your 7-role research paper workflow.

## Phase 1: Foundation (Before TASK-1)

- [ ] Read `Agent-Allocations.md` completely
- [ ] Review Pi extensions documentation: `/docs/extensions.md`
- [ ] Review containerization guide: `/docs/containerization.md`
- [ ] Confirm Parley disclosure approved for all 7 agents + data handling
- [ ] Identify subagent runner/extension (e.g., Docker, nono sandbox, or custom)
- [ ] Verify all 7 model IDs are available in Parley:
  - [ ] gpt-5.4-mini (Coordinator)
  - [ ] claude-sonnet-5 (Text Reviewer, Writer)
  - [ ] gemini-3.1-pro (Cosmetics)
  - [ ] claude-opus-5-5 (Researcher)
  - [ ] gpt-5.3-codex (Numerical)
  - [ ] gpt-6-sol (Evaluator)

## Phase 2: Infrastructure Setup (TASK-1)

### Extension Configuration

- [ ] Create subagent runner configuration file with:
  - [ ] Per-role model ID assignments
  - [ ] Thinking effort settings (Low, Medium, High)
  - [ ] Sandbox type (container, OS sandbox, etc.)
  - [ ] Snapshot mount (read-only for most)
  - [ ] Writable area mounts (Writer worktree only)
  - [ ] Tool restrictions (shell: disabled/restricted, network, pkg install)

### Per-Role Sandbox Setup

**Coordinator (TASK-2, TASK-9)**
- [ ] Model: gpt-5.4-mini, Thinking: Low
- [ ] Shell: Disabled
- [ ] Read: Snapshot only (routing queries)
- [ ] Network: No
- [ ] Output: Terminal (no file writes)

**Text Reviewer (TASK-3)**
- [ ] Model: claude-sonnet-5, Thinking: Medium
- [ ] Shell: Disabled
- [ ] Read: main .tex, paper-writing skill, skills directory
- [ ] Network: No
- [ ] Output: Terminal (findings only, max 1,200 tokens)

**Cosmetics Reviewer (TASK-4)**
- [ ] Model: gemini-3.1-pro, Thinking: Medium
- [ ] Shell: Disabled
- [ ] Read: PDF, figures/ directory, analytic-plot and concept-plot skills
- [ ] Network: No
- [ ] Output: Terminal (findings only, max 1,000 tokens)

**Researcher (TASK-5)**
- [ ] Model: claude-opus-5-5, Thinking: High
- [ ] Shell: Disabled
- [ ] Read: Findings, main .tex, peer-reviewed sources (via approved read-only web)
- [ ] Network: READ-ONLY WEB ONLY (no data exfiltration)
- [ ] Output: Terminal (proposal, max 3,500 tokens)

**Numerical Agent (TASK-6)**
- [ ] Model: gpt-5.3-codex, Thinking: Medium/High for novel methods
- [ ] Shell: RESTRICTED (approved commands only, no package install)
- [ ] Read: Snapshot + `Project/Work-In-Progress/Figures/Codes/`
- [ ] Write: `Project/Work-In-Progress/Figures/Codes/` (scripts) and `Project/Work-In-Progress/Figures/` (plots/data)
- [ ] Network: No
- [ ] Exec: Approved runtimes/languages only (Python, Julia, R, etc. as configured)
- [ ] Output: Terminal (design/results, max 2,000 tokens) + code/plots

**Evaluator (TASK-7)**
- [ ] Model: gpt-6-sol, Thinking: High
- [ ] Shell: Disabled
- [ ] Read: Proposals, numerical artifacts, peer-reviewed sources (read-only web for verification only)
- [ ] Network: READ-ONLY WEB ONLY (verification, no data exfiltration)
- [ ] Output: Terminal (scoring, max 1,500 tokens)

**Writer (TASK-8)**
- [ ] Model: claude-sonnet-5, Thinking: Medium-High
- [ ] Shell: RESTRICTED (LaTeX build command only, e.g., `latexmk -pdf main.tex`)
- [ ] Read: Approved proposals, numerical artifacts
- [ ] Write: Isolated worktree (Paper/Work-In-Progress/ copy, bibliography, Catechism copy, local output)
- [ ] Network: No
- [ ] Exec: Approved build command only
- [ ] Output: Terminal (summary, max 800 tokens) + compiled PDF

### Test Run

- [ ] Test each role in isolated sandbox with restricted permissions
- [ ] Verify no permission escalation
- [ ] Confirm each model receives correct thinking effort
- [ ] Verify read-only mounts are truly read-only
- [ ] Verify Writer worktree is truly isolated (no host home access)
- [ ] Verify numerical sandbox cannot install packages or access network
- [ ] Document any permission issues; resolve before TASK-2

## Phase 3: Preflight (TASK-2)

### Manuscript Preparation

- [ ] Exactly one main `.tex` file in `Paper/Work-In-Progress/`
- [ ] Build entry point clearly documented (e.g., `Paper/Work-In-Progress/main.tex`)
- [ ] `Paper/Work-In-Progress/LatexInclusion/Local-Catechism-Def.tex` exists
- [ ] `Paper/Work-In-Progress/LatexInclusion/Local-Definitions.tex` exists and includes notation
- [ ] Bibliography file (`.bib`) identified and readable
- [ ] `Project/Work-In-Progress/Figures/` exists (or will be created)
- [ ] `Project/Work-In-Progress/Figures/Codes/` ready (for numerical scripts)
- [ ] All required skills present:
  - [ ] paper-writing skill
  - [ ] analytic-plot skill
  - [ ] concept-plot skill
  - [ ] citation skill (optional, for bibliography management)

### Baseline Build

- [ ] Clean clone/snapshot of `Paper/Work-In-Progress/` captured
- [ ] Build command documented (e.g., `cd Paper/Work-In-Progress && latexmk -pdf main.tex`)
- [ ] Baseline build succeeds with clean output directory
- [ ] Build log saved (for reproducibility verification)
- [ ] Main `.tex` file compiles without unresolved citations/references
- [ ] PDF output verified to match expected structure

### Parley Verification

- [ ] Parley disclosure approved for all 7 agents
- [ ] Data handling policy reviewed and approved
- [ ] Credentials outside sandboxes (no exposure to workers)
- [ ] Proxy/approved integration for Parley access documented

### Snapshot Capture

- [ ] Clean, immutable snapshot recorded with:
  - [ ] Snapshot ID / commit hash
  - [ ] Timestamp
  - [ ] All file checksums or commit message
  - [ ] Build baseline log
  - [ ] All file paths (relative to project root)

## Phase 4: Parallel Review (TASK-3 & TASK-4)

### Text Reviewer (TASK-3)

- [ ] Has read access to main `.tex` and paper-writing skill
- [ ] Produces 1–5 scores with evidence:
  - [ ] (1) Scholarly voice and clarity
  - [ ] (2) Introduction and problem framing
  - [ ] (3) Paragraph-to-paragraph flow
  - [ ] (4) Compliance with paper-writing rules
  - [ ] (5) Preliminary novelty concern (facts, not verdict)
  - [ ] (6) Actionability of claimed results
- [ ] Findings include stable locations (line numbers, page numbers)
- [ ] Sent to: Writer (for 1–4) and Researcher (for 5–6)
- [ ] Output ≤ 1,200 tokens

### Cosmetics Reviewer (TASK-4)

- [ ] Has read access to PDF and figures directory
- [ ] Applies analytic-plot skill to data plots
- [ ] Applies concept-plot skill to conceptual diagrams
- [ ] Inspects at final document size:
  - [ ] Clipping, legibility, alignment, spacing
  - [ ] Contrast, consistency, figure-rule violations
- [ ] For numerical plots: compares against saved results
- [ ] For equations: includes specific page/equation references with LaTeX evidence
- [ ] Sent to: Writer only
- [ ] Output ≤ 1,000 tokens

## Phase 5: Conditional Work (TASK-5, TASK-6, TASK-7)

### Researcher (TASK-5) — Only if TASK-3 findings warrant

- [ ] Receives Text Reviewer findings (novelty/improvement gaps)
- [ ] Searches peer-reviewed sources only
- [ ] For each proposal:
  - [ ] States assumptions explicitly
  - [ ] Defines all symbols
  - [ ] Shows complete derivation/proof
  - [ ] Identifies manuscript additions needed
- [ ] Every citation includes: title, authors, venue/year, DOI or stable URL
- [ ] Clearly separates facts from hypotheses
- [ ] Output ≤ 3,500 tokens (including equations and citation metadata)
- [ ] Sends to: Evaluator

### Numerical Agent (TASK-6) — Only if TASK-5 or TASK-7 approval

- [ ] **Before running experiments**: Get Evaluator approval of design
- [ ] Experiment design includes:
  - [ ] Research question
  - [ ] Equations/model
  - [ ] Assumptions
  - [ ] Inputs and ranges
  - [ ] Metrics and baselines
  - [ ] Expected checks
- [ ] All scripts in `Project/Work-In-Progress/Figures/Codes/`:
  - [ ] Deterministic (no unseeded randomness)
  - [ ] Documented with command, runtime versions, dependencies
  - [ ] Include seeds, parameters, units, tolerances
- [ ] Generated plots saved to `Project/Work-In-Progress/Figures/` with metadata
- [ ] Raw/intermediate data in clearly named subfolder (not committed unless required)
- [ ] Outputs checked against:
  - [ ] Analytic limiting cases
  - [ ] Dimensional/unit consistency
  - [ ] Known benchmarks
  - [ ] Independent calculations
- [ ] Sensitivity to material parameters documented
- [ ] Output ≤ 2,000 tokens (excluding code/tables)
- [ ] Sends to: Evaluator

### Evaluator (TASK-7)

- [ ] **Max 2 Researcher rounds, max 2 Numerical rounds**
- [ ] For Researcher proposals: scores 1–5 on:
  - [ ] Novelty supported by cited literature
  - [ ] Improvement over current result
  - [ ] Mathematical consistency
- [ ] All proof steps checked independently
- [ ] Counterexamples and edge cases identified
- [ ] For Numerical work:
  - [ ] Model/equations independently inspected
  - [ ] Code, inputs, seeds, units, command verified
  - [ ] Key values spot-checked or reproduced
  - [ ] Uncertainty and sensitivity verified
- [ ] Acceptance threshold: All three scores ≥ 4 AND no correctness-critical issues
- [ ] On acceptance, sends to Writer:
  - [ ] Approved claims/definitions
  - [ ] Exact citation keys and metadata
  - [ ] Numerical script paths and run commands
  - [ ] Proof/numerical caveats
- [ ] Output ≤ 1,500 tokens
- [ ] Unresolved issues after 2 rounds → escalate to human

## Phase 6: Writing & Verification (TASK-8 & TASK-9)

### Writer (TASK-8)

- [ ] Works in isolated worktree ONLY (not live project)
- [ ] Integrates only accepted, actionable recommendations
- [ ] Follows paper-writing and citation skills
- [ ] Changes to manuscript, Catechism, definitions, bibliography only
- [ ] Preserves Notation content (never edits)
- [ ] New/revised text behind one disabled color macro:
  - [ ] Defined in `Local-Definitions.tex`
  - [ ] Documented in LaTeX comments
  - [ ] Can be disabled without breaking compilation
- [ ] Compiles main `.tex` in clean output directory:
  - [ ] Using documented build command
  - [ ] Resolves all LaTeX errors
  - [ ] Resolves unresolved citations/references
  - [ ] Rebuild as needed to resolve references
- [ ] Returns:
  - [ ] Change summary (≤ 800 tokens)
  - [ ] Changed-file list
  - [ ] Exact build command and result
  - [ ] Any remaining non-fatal warnings
  - [ ] Unresolved items (if any)

### Verifier (TASK-9) — Independent patch review

- [ ] Diff reviewed for scope compliance
- [ ] No pre-abstract content changed
- [ ] No Notation content removed
- [ ] Every new claim verified against evidence
- [ ] Every new citation resolves to valid BibTeX entry
- [ ] No duplicate or missing citation keys
- [ ] Mathematical definitions checked before use
- [ ] Symbols and notation consistent throughout
- [ ] All proofs independently checked
- [ ] Edge cases and counterexamples identified
- [ ] Numerical results rerun in clean sandbox:
  - [ ] Same command, runtime, dependencies
  - [ ] Key values spot-checked independently
  - [ ] Uncertainty/sensitivity verified
- [ ] Main `.tex` rebuilt in clean output directory:
  - [ ] Successful exit
  - [ ] No unresolved citations/references
  - [ ] LaTeX warnings/errors logged
- [ ] Final PDF inspected:
  - [ ] Figure clipping and alignment verified
  - [ ] Equation spacing and formatting checked
  - [ ] Text readability at final size
  - [ ] Style consistency (analytic-plot, concept-plot)
- [ ] Text and Cosmetics Reviewers rerun on final snapshot:
  - [ ] Any blocking findings fixed or escalated
- [ ] Color macro verified to disable without breaking compilation
- [ ] Bibliography and outputs reproducible from recorded snapshot
- [ ] All checks passed → ready for human review

## Phase 7: Release & Archive (TASK-10)

**Only after human approval of final PDF and verification checks**

- [ ] Copy exact verified `Paper/Work-In-Progress/` tree to `Project/AI-Versions/[version-id]/`
- [ ] Copy required numerical code from `Project/Work-In-Progress/Figures/Codes/`
- [ ] Update `Project/AI-Versions/version.md`:
  - [ ] Snapshot ID / commit hash
  - [ ] Timestamp
  - [ ] Model IDs (gpt-5.4-mini, claude-sonnet-5, etc.)
  - [ ] Thinking efforts (Low, Medium, High per role)
  - [ ] Tool permissions recorded
  - [ ] Sandbox type and restrictions
  - [ ] Output directory paths
  - [ ] Approval notes and sign-off
- [ ] Verify code-to-output paths preserved
- [ ] Check archived tree matches approved version
- [ ] Confirm no credentials, scratch files, or unintended artifacts
- [ ] Bibliography and scripts reproducible from snapshot
- [ ] Archive complete and immutable

## Troubleshooting & Escalations

### Build Failure in TASK-8 or TASK-9
- [ ] Document LaTeX error in task comment
- [ ] Do NOT mark as complete
- [ ] Return to Writer for fix
- [ ] Re-verify before proceeding

### Conflicting Recommendations
- [ ] Writer documents conflict in task comment
- [ ] Escalates to human for decision
- [ ] Do NOT invent integration or choose automatically

### Unresolved Issues After 2 Rounds
- [ ] Researcher or Numerical Agent cannot resolve in 2 rounds
- [ ] Evaluator documents issue and escalates to human
- [ ] Human reviews and decides next steps

### Citation Errors or Duplicates
- [ ] Evaluator detects in verification
- [ ] Rejects proposal or sends back to Writer/Researcher
- [ ] Must be fixed before TASK-9 approval

### Numerical Reproducibility Failure
- [ ] Verifier reruns script in clean sandbox
- [ ] If different results: rejects and sends back to Numerical Agent
- [ ] Document discrepancy, random seed, dependencies
- [ ] Must match before archive

### Sandbox Restrictions Not Enforced
- [ ] Stop TASK-1 completion
- [ ] Debug extension/runner configuration
- [ ] Verify Docker/nono/sandbox tool
- [ ] Do NOT proceed until restrictions verified

## Sign-Off Checklist

Before moving TASK-10 to Done:

- [ ] All 10 tasks completed in order
- [ ] All acceptance criteria marked as complete
- [ ] Diff and PDF reviewed by human
- [ ] All verification checks passed
- [ ] Archive created in `Project/AI-Versions/`
- [ ] `version.md` complete with metadata
- [ ] No credentials or scratch data in archive
- [ ] Reproducibility verified for all numerical work
- [ ] Final snapshot immutable and version-tagged

---

## Quick Command Reference

```bash
# View all tasks
backlog task list --plain

# Check specific task status
backlog task view TASK-8 --plain

# Update task status
backlog task edit TASK-3 --status "In Progress"

# Mark acceptance criterion complete
backlog task edit TASK-9 --check-ac 1

# Add finding/escalation comment
backlog task edit TASK-7 --comment "Derivation on page 3 requires additional justification"

# Move to Done with summary
backlog task edit TASK-9 --status "Done" --final-summary "All checks passed, ready for release"

# Search for issues
backlog task search "critical" --plain

# Filter by label
backlog task list --labels "reviewer-text" --plain
```

---

**Ready to launch?** Start with TASK-1 setup, then read `backlog instructions task-execution` before beginning any role's work.
