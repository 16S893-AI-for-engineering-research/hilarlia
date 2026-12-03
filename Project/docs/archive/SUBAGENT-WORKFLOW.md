# Research Paper Subagent Workflow Guide

This document explains how to set up, track, and execute the 7-role research paper review workflow using Pi subagents and Backlog.md task management.

## Quick Start: Backlog Task Workflow

### View Current Status
```bash
# See all tasks by status
backlog task list --plain

# See tasks you need to work on
backlog task list --status "In Progress" --plain

# Search for specific work
backlog task search "Text Reviewer" --plain
```

### Update Task Status
```bash
# When starting a role's work
backlog task edit TASK-3 --status "In Progress"

# When completed
backlog task edit TASK-3 --status "Done"

# Add notes (searchable, hidden from main view)
backlog task edit TASK-3 --notes "Reviewed prose in Introduction (pp. 1–3), checked novelty concerns"
```

### Add Findings/Comments
```bash
# If a reviewer finds critical issues, add a sub-task
backlog task create \
  "Critical: Novelty claim unsupported (from Text Reviewer)" \
  -p TASK-5 \
  -s "To Do"

# Or add a comment to track discussion
backlog task edit TASK-7 --comment "Awaiting Researcher revision on derivation page 3"
```

## Task Structure & Dependencies

```
TASK-1: Setup (⚙️  Foundation)
  ↓
TASK-2: Preflight (🚪 Gate 1)
  ├→ TASK-3: Text Reviewer (parallel ∥)
  ├→ TASK-4: Cosmetics Reviewer (parallel ∥)
  │
  ├→ TASK-5: Researcher (conditional on findings)
  │   ├→ TASK-6: Numerical Agent (if experiments needed)
  │   │
  │   └→ TASK-7: Evaluator (verifies both)
  │       ↓
  └→ TASK-8: Writer (⚙️  Synthesis, needs all approvals)
        ↓
      TASK-9: Verify (🚪 Gate 2)
        ↓
      TASK-10: Release & Archive (📦 Terminal)
```

## Role Assignments & Task Labels

| Task | Role | Labels | Model | Thinking | Can Write? |
|------|------|--------|-------|----------|-----------|
| TASK-1 | Setup | setup | N/A | N/A | Config |
| TASK-2 | Coordinator | coordinator,preflight | gpt-5.4-mini | Low | No |
| TASK-3 | A-Text Reviewer | reviewer-text,parallel | claude-sonnet-5 | Medium | No |
| TASK-4 | A-Cosmetics | reviewer-cosmetics,parallel | gemini-3.1-pro | Medium | No |
| TASK-5 | A-Researcher | researcher,conditional | claude-opus-5-5 | High | No |
| TASK-6 | A-Numerical | numerical-agent,conditional | gpt-5.3-codex | Medium/High | Codes/,Figures/ only |
| TASK-7 | A-Evaluator | evaluator,conditional | gpt-6-sol | High | No |
| TASK-8 | A-Writer | writer,gate | claude-sonnet-5 | Medium-High | Worktree only |
| TASK-9 | Coordinator | coordinator,verification | gpt-5.4-mini | Low | No |
| TASK-10 | Release Mgr | release,archival | Human | N/A | Archive only |

## Workflow Stages

### Stage 1: Foundation & Preflight (TASK-1, TASK-2)

1. **Setup (TASK-1)**
   - Review Pi extensions documentation
   - Configure subagent runner with per-role sandboxes
   - Verify model IDs match Agent-Allocations.md table
   - Test role restrictions

2. **Preflight (TASK-2)**
   - Confirm Parley disclosure approved
   - Locate manuscript, build entry point, Catechism, notation files, bibliography
   - Capture baseline snapshot and successful build
   - Document all paths

### Stage 2: Parallel Review (TASK-3, TASK-4)

Run in parallel (both depend only on TASK-2):
- **Text Reviewer (TASK-3)**: Prose, flow, compliance, preliminary novelty
- **Cosmetics Reviewer (TASK-4)**: Figures, formatting, spacing at final size

Max output: 1,200 tokens (Text), 1,000 tokens (Cosmetics)

### Stage 3: Research & Numerics (TASK-5, TASK-6, TASK-7)

**Conditional**: Run only if reviewers found substantive gaps

- **Researcher (TASK-5)**: Proposes specific improvements with complete citations
- **Numerical Agent (TASK-6)**: Runs approved experiments; if needed, get Evaluator design approval first
- **Evaluator (TASK-7)**: Independently verifies both; scores each 1–5 on three criteria

Acceptance gate: All three scores ≥4, no correctness-critical issues
Max iterations: 2 Researcher rounds, 2 Numerical rounds
Max outputs: 3,500 (Research), 2,000 (Numerical), 1,500 (Evaluator)

### Stage 4: Writing & Verification (TASK-8, TASK-9)

- **Writer (TASK-8)**: Integrates approved changes, compiles, produces change summary
- **Verify (TASK-9)**: Independent patch review, reproducibility check, final build, PDF inspection

### Stage 5: Release (TASK-10)

After human approval: Archive verified snapshot to `Project/AI-Versions/`

## Tracking Findings & Issues

### Escalation Pattern

When a reviewer finds critical issues:

```bash
# 1. Mark the issue in the reviewer task
backlog task edit TASK-3 --comment "Critical issue found: Claims on page 5 unsupported"

# 2. Create a linked sub-task for the fix
backlog task create \
  "Fix: Verify sources for page 5 claims" \
  -p TASK-5 \
  --ac "All claims verified against cited sources"

# 3. Evaluator checks the fix before Writer integrates
backlog task edit TASK-7 --comment "Awaiting Researcher fix for claim verification"
```

### Handling Conflicts

If Writer receives conflicting recommendations:

```bash
backlog task edit TASK-8 --comment "Conflict: Text Reviewer and Cosmetics Reviewer disagree on equation spacing. Escalating to human."
```

## Acceptance Criteria Tracking

Check off acceptance criteria as work progresses:

```bash
# Check criterion #1
backlog task edit TASK-2 --check-ac 1

# View task with criteria status
backlog task view TASK-2 --plain
```

## Before Task Completion

**Required**: Read the matching detailed guide:
- Before creating: `backlog instructions task-creation`
- Before executing: `backlog instructions task-execution`
- Before finishing: `backlog instructions task-finalization`

Example final workflow:

```bash
# 1. Read finalization guide
backlog instructions task-finalization

# 2. Verify all acceptance criteria
backlog task view TASK-9 --plain  # Check all criteria

# 3. Mark as done with final summary
backlog task edit TASK-9 --status "Done" --final-summary \
  "Build succeeded, all citations resolved, numerical results verified, PDF inspected for alignment/readability. Color macro disables without breaking compilation. Archive ready for human approval."
```

## Useful Commands

```bash
# List tasks by label
backlog task list --labels "reviewer-text" --plain

# Find all unresolved issues
backlog task search "critical" --plain

# Check what's blocking a task
backlog task view TASK-8 --plain  # Shows dependencies

# Track completion across all roles
backlog task list --status "Done" --plain

# See current active work
backlog task list --status "In Progress" --plain
```

## Reference Files

- **Agent-Allocations.md**: Role definitions, model assignments, run order, security requirements
- **AGENTS.md**: Backlog workflow guidelines
- **paper-writing skill**: Follow when Writer edits manuscript
- **analytic-plot, concept-plot skills**: Apply to figures before Cosmetics review
- **Pi extensions docs**: For subagent runner setup

## Troubleshooting

### "Acceptance criteria not met"
→ Verify acceptance criteria explicitly in task comment before marking as done

### "Conflicting recommendations"
→ Writer asks human; document conflict in TASK-8 comment

### "Unresolved issues at verification"
→ Create linked sub-task; escalate to Researcher or Numerical Agent (max 2 rounds each)

### "Build failure in Writer task"
→ Add LaTeX error to TASK-8 comment; do NOT move to Done until resolved

### "Citation missing or duplicate"
→ Evaluator rejects; Researcher/Writer must fix before move to Done

## Next Steps

1. **Now**: Review Agent-Allocations.md for security requirements
2. **Next**: Set up subagent runner extension (TASK-1)
3. **Then**: Run Preflight (TASK-2) and capture snapshot
4. **Start**: Parallel reviewers (TASK-3, TASK-4)
5. **Monitor**: Backlog for conditional tasks (TASK-5, TASK-6, TASK-7)
