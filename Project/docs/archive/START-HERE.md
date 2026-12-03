# 🎯 START HERE: Research Paper Subagent Workflow

You asked two questions and I've set up the complete system to answer them.

## Your Questions → Complete Answers

### Q1: "How do I setup different sub-agents to start this job?"

**Answer:** See `SETUP-CHECKLIST.md` → Phase 1: Foundation + Phase 2: Infrastructure Setup

```bash
# 1. Review security spec
cat Agent-Allocations.md

# 2. Set up subagent extension (TASK-1)
backlog task view TASK-1 --plain

# 3. Configure per-role sandboxes with correct models and permissions
# (See SUBAGENT-ARCHITECTURE.md for role-by-role requirements)

# 4. Run preflight to capture baseline (TASK-2)
# 5. Launch parallel reviewers (TASK-3 & TASK-4)
```

### Q2: "How can I use backlog to manage and track the changes?"

**Answer:** See `SUBAGENT-WORKFLOW.md` + `QUICK-REFERENCE.md`

```bash
# View status
backlog task list --plain

# Start working
backlog task edit TASK-3 --status "In Progress"

# Add findings
backlog task edit TASK-3 --notes "Found issue on page 5"

# Mark complete
backlog task edit TASK-3 --status "Done" --final-summary "..."

# Track issues
backlog task search "critical" --plain
```

---

## 📖 Reading Order (Choose One)

### 🚀 Quick Start (15 minutes)
1. `QUICK-REFERENCE.md` — Commands, limits, permissions at a glance
2. `backlog task list --plain` — See your 10 tasks
3. `backlog task edit TASK-1 --status "In Progress"` — Start setup

### 📚 Complete Understanding (45 minutes)
1. `QUICK-REFERENCE.md` — Overview
2. `SUBAGENT-ARCHITECTURE.md` — How roles work together
3. `SUBAGENT-WORKFLOW.md` — Backlog command patterns
4. `README-SUBAGENT-SETUP.md` — Full execution plan

### ✅ Detailed Setup (2+ hours)
1. `README-SUBAGENT-SETUP.md` — Full overview
2. `SETUP-CHECKLIST.md` — Phase-by-phase with checklists
3. `SUBAGENT-ARCHITECTURE.md` — Security and sandboxes
4. `Agent-Allocations.md` — Source specification

---

## 🎯 The 10-Task Workflow at a Glance

```
TASK-1: Setup (⚙️ Infrastructure)
  ↓ (configure extension, verify permissions)
TASK-2: Preflight (🚪 Gate 1)
  ├→ TASK-3: Text Reviewer (parallel ∥)
  ├→ TASK-4: Cosmetics Reviewer (parallel ∥)
  │ (if findings warrant research)
  ├→ TASK-5: Researcher
  │  ├→ TASK-6: Numerical (if experiments needed)
  │  └→ TASK-7: Evaluator (verifies both)
  │
  └→ TASK-8: Writer (synthesis in isolated worktree)
       ↓
     TASK-9: Verify (🚪 Gate 2)
       ↓
     TASK-10: Release (📦 Archive)
```

**Key Points:**
- 🔒 Each role in isolated sandbox with role-specific permissions
- 🎯 Reviewers produce findings with stable locations
- ⚖️ Evaluator independently verifies all proposals
- ✍️ Writer works in isolated worktree (never touches live project)
- ✅ All changes must pass verification before release
- 👤 Human approval required before archiving

---

## 📋 What's Been Created

### 10 Backlog Tasks (All Ready)
- TASK-1 through TASK-10
- Full descriptions, acceptance criteria, and dependencies
- Located in: `/backlog/tasks/`

### 6 Guide Documents

| File | Purpose | Read When |
|------|---------|-----------|
| **QUICK-REFERENCE.md** | Commands, limits, permissions table | Need quick info |
| **SUBAGENT-ARCHITECTURE.md** | Sandbox model, data flow, security | Understanding architecture |
| **SUBAGENT-WORKFLOW.md** | Backlog commands & patterns | Managing tasks |
| **SETUP-CHECKLIST.md** | Phase-by-phase setup verification | Executing setup |
| **README-SUBAGENT-SETUP.md** | Complete workflow guide | Overall picture |
| **START-HERE.md** | This file | Entry point |

### Reference Documents
- `Agent-Allocations.md` — Role specs, models, security requirements
- `AGENTS.md` — Backlog guidelines and critical instructions

---

## 🚀 Next 3 Actions (Right Now)

### Action 1: Quick Read (5 min)
```bash
cat QUICK-REFERENCE.md
```

### Action 2: View Your Tasks
```bash
backlog task list --plain
```

### Action 3: Start TASK-1
```bash
backlog task view TASK-1 --plain
backlog task edit TASK-1 --status "In Progress"
backlog instructions task-execution
```

---

## 🔐 Security Summary

✓ **Per-role isolation**: Each subagent runs in separate sandbox with role-specific permissions  
✓ **No unrestricted shell**: Models get terminal output only (except restricted Numerical & Writer LaTeX build)  
✓ **No package installs**: Dependencies preinstalled, no runtime installs allowed  
✓ **Network disabled**: Except Researcher & Evaluator (read-only web verification only)  
✓ **Live project protected**: Read-only except Writer (isolated worktree)  
✓ **All changes verified**: Independent verification before merge  
✓ **Archive gated**: Only after human approval  

→ See `SUBAGENT-ARCHITECTURE.md` for security model details

---

## ⚡ Critical Reminders

⚠️ **Before starting TASK-2**: Read `backlog instructions task-execution`  
⚠️ **Before marking tasks Done**: Read `backlog instructions task-finalization`  
⚠️ **Token limits enforced**: 1,200 (Text) to 3,500 (Researcher) tokens max  
⚠️ **Evaluator caps iterations**: Max 2 Researcher rounds, 2 Numerical rounds  
⚠️ **Writer isolation**: Works ONLY in isolated worktree, never touches live project  
⚠️ **Verification required**: All changes must pass TASK-9 checks before release  
⚠️ **Human gate**: Archive (TASK-10) only after human approval  

---

## 📚 Command Quick Reference

```bash
# View current work
backlog task list --plain                          # All tasks by status
backlog task list --status "In Progress" --plain   # Current work
backlog task view TASK-3 --plain                   # Full task details

# Manage a task
backlog task edit TASK-3 --status "In Progress"   # Start working
backlog task edit TASK-3 --notes "Found issue"    # Add notes
backlog task edit TASK-2 --check-ac 1             # Mark criteria complete
backlog task edit TASK-3 --status "Done" --final-summary "Done"  # Finish

# Track issues
backlog task search "critical" --plain             # Find urgent issues
backlog task list --labels "reviewer-text"         # Filter by role
```

→ See `SUBAGENT-WORKFLOW.md` for complete command guide

---

## 🎬 Ready to Launch?

You have:
- ✅ 10 tasks with dependencies configured
- ✅ 6 comprehensive guides
- ✅ Complete security model documented
- ✅ All Backlog commands explained

**Begin with:** `QUICK-REFERENCE.md`  
**Then:** `backlog task edit TASK-1 --status "In Progress"`  
**Then:** `backlog instructions task-execution`

---

## Questions? Which Document to Read

- **"What are the commands?"** → `SUBAGENT-WORKFLOW.md`
- **"What are the token limits?"** → `QUICK-REFERENCE.md`
- **"How are the roles isolated?"** → `SUBAGENT-ARCHITECTURE.md`
- **"What's the complete setup?"** → `README-SUBAGENT-SETUP.md`
- **"Do I need a checklist?"** → `SETUP-CHECKLIST.md`
- **"What are the models & specs?"** → `Agent-Allocations.md`

---

**Your system is ready. Good luck! 🚀**
