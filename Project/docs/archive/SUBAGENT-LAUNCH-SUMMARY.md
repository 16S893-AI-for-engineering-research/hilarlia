# Subagent Workflow: Launch Summary

You now have a complete **7-role research paper review system** set up for Pi subagents, tracked and managed through Backlog.md.

## What's Been Created

### 10 Sequential Backlog Tasks

```
TASK-1  Setup: Configure subagent extension and role sandboxes
        ↓ (after TASK-1 complete)
TASK-2  Preflight: Verify manuscript and capture snapshot  ← 🚪 Gate 1
        ├→ TASK-3  A-Text Reviewer: Prose and narrative critique (parallel)
        ├→ TASK-4  A-Cosmetics Reviewer: Figures and formatting (parallel)
        │
        ├→ TASK-5  A-Researcher: Literature and math proposals (conditional)
        │   ├→ TASK-6  A-Numerical: Experiment design & plots (conditional)
        │   └→ TASK-7  A-Evaluator: Independent verification (conditional)
        │
        └→ TASK-8  A-Writer: Integrate changes and compile ← ⚙️  Synthesis
                ↓
              TASK-9  Verify: Final patch review and build validation ← 🚪 Gate 2
                ↓
              TASK-10 Release & Archive: Approved version snapshot ← 📦 Terminal
```

**Status**: All tasks created, dependencies linked, ready to execute

### Three Guidance Documents

1. **SUBAGENT-WORKFLOW.md**
   - How to use Backlog commands for task management
   - Role assignments and task labels
   - Workflow stages with token limits
   - Escalation patterns for conflicts/issues
   - Common commands and troubleshooting

2. **SUBAGENT-ARCHITECTURE.md**
   - Per-role sandbox configuration (visual)
   - Data flow diagram
   - Security guarantees
   - Dependency graph
   - Model selection rationale

3. **SETUP-CHECKLIST.md**
   - Phase-by-phase checklist (7 phases)
   - Specific acceptance criteria for each phase
   - Role-by-role sandbox requirements
   - Test run verification steps
   - Troubleshooting guide
   - Sign-off checklist

## Next Steps: Three Phases

### Phase 1: Immediate (This Week)

1. **Review security requirements**
   ```bash
   cat /Users/ufukkeskin/Project/Agent-Allocations.md
   ```
   Focus on: Runtime & security section, Model allocation table

2. **Set up subagent infrastructure (TASK-1)**
   - Decide on extension/runner (Docker, nono, custom)
   - Read Pi extensions docs: `/docs/extensions.md`
   - Read containerization guide: `/docs/containerization.md`
   - Create configuration with per-role model IDs and sandbox settings
   - Run test to verify role restrictions work

3. **Run Preflight verification (TASK-2)**
   ```bash
   backlog task edit TASK-2 --status "In Progress"
   ```
   - Confirm Parley disclosure approved
   - Locate all required files (main .tex, Catechism, bibliography, figures, codes)
   - Build baseline snapshot
   - Update TASK-2 with paths and snapshot ID

### Phase 2: Review Stage (Week 2)

4. **Launch parallel reviewers (TASK-3 & TASK-4)**
   ```bash
   backlog task edit TASK-3 --status "In Progress"
   backlog task edit TASK-4 --status "In Progress"
   ```
   - Both run on read-only snapshot
   - Text Reviewer: pros, flow, novelty concerns (→ Writer + Researcher)
   - Cosmetics Reviewer: figures, spacing (→ Writer)
   - Each produces findings with specific locations

5. **Monitor for conditional work (TASK-5)**
   - If reviewers find substantive novelty gaps → Researcher needed
   - Researcher proposes improvements with complete citations
   - Document findings in TASK-5 comment

6. **Conditional: Run Numerical Agent (TASK-6)**
   - Only if Researcher proposes quantitative claims
   - Get Evaluator approval of experiment design first
   - Run in restricted sandbox, save code/plots/metadata

### Phase 3: Integration & Release (Week 3+)

7. **Evaluator verification (TASK-7)**
   - Independently verify all proposals
   - Score 1–5 on: novelty, improvement, consistency
   - Accept only if all ≥ 4, no correctness issues
   - Max 2 rounds each for Researcher and Numerical

8. **Writer integration (TASK-8)**
   - Use only accepted findings
   - Work in isolated worktree (not live project)
   - Compile and resolve citations
   - Return change summary + build success

9. **Final verification (TASK-9)**
   - Review complete diff
   - Rerun numerical experiments
   - Rebuild from snapshot
   - Inspect final PDF
   - Rerun reviewers on final version
   - All checks pass → ready for human review

10. **Release & archive (TASK-10)**
    - After human approval only
    - Copy to `Project/AI-Versions/`
    - Update version metadata
    - Verify reproducibility

## Key Backlog Commands

### See What's Next
```bash
backlog task list --status "To Do" --plain
```

### Start a Task
```bash
backlog task edit TASK-3 --status "In Progress"
```

### Add Findings/Notes
```bash
backlog task edit TASK-3 --notes "Reviewed intro paragraph structure; novelty concern noted on page 5"
```

### Mark Acceptance Criteria Complete
```bash
backlog task edit TASK-2 --check-ac 1
backlog task edit TASK-2 --check-ac 2
```

### Finish a Task
```bash
backlog instructions task-finalization  # Read first!
backlog task edit TASK-3 --status "Done" --final-summary "Text review complete; 3 findings sent to Writer"
```

### Track Issues
```bash
backlog task search "critical" --plain
backlog task list --labels "reviewer-text" --plain
```

## Important Constraints

✅ **Security & Execution**
- Each role runs in isolated sandbox with restricted permissions
- No unrestricted shell, no package installs, no unneeded network access
- Live project read-only except Writer (isolated worktree only)
- All changes must pass independent verification before merge
- Archive happens AFTER human approval, never before

✅ **Workflow Gates**
- Gate 1 (TASK-2): Snapshot captured, baseline build verified
- Gate 2 (TASK-9): All checks pass, diff reviewed, PDF inspected
- Human approval: Before TASK-10 (release & archive)

✅ **Task Limits**
- Text Reviewer: ≤ 1,200 tokens
- Cosmetics Reviewer: ≤ 1,000 tokens
- Researcher: ≤ 3,500 tokens (including equations)
- Numerical Agent: ≤ 2,000 tokens (excluding code)
- Evaluator: ≤ 1,500 tokens
- Writer: ≤ 800 tokens
- Evaluator: Max 2 Researcher rounds, max 2 Numerical rounds

✅ **Before Each Task**, Read Required Guide
- `backlog instructions task-creation` (for TASK-1 expansion)
- `backlog instructions task-execution` (before TASK-2+)
- `backlog instructions task-finalization` (before marking Done)

## Reference Files in Project Root

- `Agent-Allocations.md` — Role definitions, models, security requirements, run order
- `AGENTS.md` — Backlog workflow guidelines (critical instruction)
- `SUBAGENT-WORKFLOW.md` — Backlog commands and task tracking
- `SUBAGENT-ARCHITECTURE.md` — Sandbox config, data flow, security guarantees
- `SETUP-CHECKLIST.md` — Phase-by-phase setup and verification

## Skills Required

Apply these during appropriate tasks:

- `paper-writing` skill → Used by Text Reviewer & Writer
- `analytic-plot` skill → Used by Cosmetics Reviewer (data plots)
- `concept-plot` skill → Used by Cosmetics Reviewer (diagrams)
- `citation` skill → Used by Writer (for bibliography integration)

## Ready to Launch?

1. ✅ You have 10 tasks with dependencies configured
2. ✅ You have security requirements and architecture documented
3. ✅ You have phase-by-phase checklist and commands
4. ✅ You understand role assignments and constraints

**Next action:**
```bash
# Start TASK-1 setup
backlog task edit TASK-1 --status "In Progress"

# Read detailed execution guide
backlog instructions task-execution
```

Then follow the execution guide before assigning and planning TASK-1 work.

---

**Questions?**
- Architecture details → `SUBAGENT-ARCHITECTURE.md`
- Workflow tracking → `SUBAGENT-WORKFLOW.md`
- Setup steps → `SETUP-CHECKLIST.md`
- Backlog commands → `backlog task create --help` or `backlog instructions overview`
