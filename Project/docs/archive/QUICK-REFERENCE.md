# Quick Reference Card: Subagent Workflow

## Immediate Commands

```bash
# See current status
backlog task list --plain

# Start a task
backlog task edit TASK-1 --status "In Progress"

# Add notes while working
backlog task edit TASK-3 --notes "Checked prose flow and novelty concerns"

# Mark acceptance criteria complete
backlog task edit TASK-2 --check-ac 1
backlog task edit TASK-2 --check-ac 2

# Complete a task (after reading task-finalization guide)
backlog task edit TASK-3 --status "Done" --final-summary "Text review complete"

# Check what depends on your task
backlog task view TASK-8 --plain

# Find issues
backlog task search "critical" --plain
```

## Task Structure

```
1. Setup (⚙️)
   ↓
2. Preflight (🚪 Gate 1)
   ├→ 3. Text Reviewer (parallel ∥)
   ├→ 4. Cosmetics Reviewer (parallel ∥)
   ├→ 5. Researcher (if findings)
   │  ├→ 6. Numerical (if needed)
   │  └→ 7. Evaluator (verifies both)
   ├→ 8. Writer (synthesis)
   ├→ 9. Verify (🚪 Gate 2)
   └→ 10. Release (📦)
```

## Role → Token Limits

| TASK | Role | Max Tokens | Output Type |
|------|------|-----------|------------|
| 3 | Text Reviewer | 1,200 | Findings (terminal) |
| 4 | Cosmetics | 1,000 | Findings (terminal) |
| 5 | Researcher | 3,500 | Proposal (terminal) |
| 6 | Numerical | 2,000 | Results + code/plots |
| 7 | Evaluator | 1,500 | Scores + routing |
| 8 | Writer | 800 | Summary + compiled PDF |

## Role → Sandbox Access

| TASK | Role | Read | Write | Shell | Network |
|------|------|------|-------|-------|---------|
| 2,9 | Coordinator | Snapshot | NO | NO | NO |
| 3 | Text | .tex, skills | NO | NO | NO |
| 4 | Cosmetics | PDF, figs | NO | NO | NO |
| 5 | Researcher | Findings, web | NO | NO | READ-ONLY web |
| 6 | Numerical | Snapshot, Codes/ | Codes/, Figs/ | RESTRICTED | NO |
| 7 | Evaluator | Proposals | NO | NO | READ-ONLY web |
| 8 | Writer | Approved items | Worktree ONLY | LaTeX build | NO |

## Before Each Phase: Read the Guide

- **Creating tasks**: `backlog instructions task-creation`
- **Executing tasks**: `backlog instructions task-execution` (read BEFORE TASK-2)
- **Finishing tasks**: `backlog instructions task-finalization` (read BEFORE marking Done)

## Escalation Pattern

**If reviewer finds critical issue:**
```bash
# 1. Document in task comment
backlog task edit TASK-3 --comment "Critical: Page 5 claims unsupported"

# 2. Create linked sub-task
backlog task create "Fix: Verify sources" -p TASK-5 -s "To Do"

# 3. Track resolution
backlog task edit TASK-7 --comment "Awaiting fix from TASK-5"
```

## Gates & Approvals

🚪 **Gate 1 (TASK-2 complete)**: Snapshot captured, baseline build verified
🚪 **Gate 2 (TASK-9 complete)**: All checks pass, diff reviewed, PDF inspected
✅ **Human approval**: Required before TASK-10 (archive)

## Files to Reference

| File | Purpose |
|------|---------|
| Agent-Allocations.md | Role definitions, models, security, run order |
| SUBAGENT-ARCHITECTURE.md | Sandbox config, data flow, security |
| SUBAGENT-WORKFLOW.md | Backlog commands, tracking, patterns |
| SETUP-CHECKLIST.md | Phase-by-phase setup & verification |

## Red Flags

🚨 **Stop and escalate if:**
- Sandbox restrictions not enforced (fix TASK-1)
- Build fails in TASK-8 (don't proceed)
- Citation unresolved in TASK-9 (don't approve)
- Numerical results don't match in verification (don't archive)
- Any model gets unrestricted shell (fix TASK-1)
- Pre-abstract manuscript content changed (reject TASK-9)

## Success Checklist

✅ All 10 tasks created with dependencies
✅ Role assignments match Agent-Allocations.md
✅ Token limits enforced
✅ Sandbox restrictions verified
✅ Baseline build captured and reproducible
✅ Reviewers produce findings with locations
✅ Evaluator independently verifies proposals
✅ Writer works in isolated worktree
✅ Final verification passes all checks
✅ Archive created after human approval

---

**Start here:** `backlog task edit TASK-1 --status "In Progress"`  
**Then read:** `backlog instructions task-execution`
