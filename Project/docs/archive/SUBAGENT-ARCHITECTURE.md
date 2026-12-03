# Subagent Architecture Overview

## Per-Role Sandbox Configuration

Each subagent runs in an isolated sandbox with role-specific permissions:

```
┌─────────────────────────────────────────────────────────────────┐
│  HOST / Parley Integration (Credentials Outside Sandboxes)      │
└─────────────────────────────────────────────────────────────────┘
            │
    ┌───────┴──────────────────────────────────────────────────┐
    │                                                            │
    ▼ (Read-only snapshot mount)                       ▼ (Writable worktree)
┌──────────────────────────────┐              ┌──────────────────────────┐
│ Immutable Project Snapshot   │              │ Writer Isolated Worktree │
│  - Paper/Work-In-Progress/   │              │  - Copy of main .tex      │
│  - Codes/ (read-only)        │              │  - Catechism copy         │
│  - Figures/ (read-only)      │              │  - Bibliography copy      │
│  - Notation (read-only)      │              │  - Local output/          │
│                              │              │  - NO host home exposure  │
└──────────────────────────────┘              └──────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                          ROLE-BASED SANDBOXES                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────────────────┐  ┌──────────────────────────┐               │
│  │ Coordinator (TASK-2, 9)  │  │ Text Reviewer (TASK-3)   │               │
│  ├──────────────────────────┤  ├──────────────────────────┤               │
│  │ Model: gpt-5.4-mini      │  │ Model: claude-sonnet-5   │               │
│  │ Thinking: Low            │  │ Thinking: Medium         │               │
│  │ Shell: NO                │  │ Shell: NO                │               │
│  │ Read: Snapshot (routes)  │  │ Read: .tex, skills       │               │
│  │ Write: NO                │  │ Write: NO (findings only)│               │
│  │ Network: NO              │  │ Network: NO              │               │
│  └──────────────────────────┘  └──────────────────────────┘               │
│                                                                             │
│  ┌──────────────────────────┐  ┌──────────────────────────┐               │
│  │ Cosmetics Reviewer (T-4) │  │ Researcher (TASK-5)      │               │
│  ├──────────────────────────┤  ├──────────────────────────┤               │
│  │ Model: gemini-3.1-pro    │  │ Model: claude-opus-5-5   │               │
│  │ Thinking: Medium         │  │ Thinking: High           │               │
│  │ Shell: NO                │  │ Shell: NO                │               │
│  │ Read: PDF, Figures/      │  │ Read: Findings, text     │               │
│  │ Write: NO                │  │ Write: NO                │               │
│  │ Network: NO              │  │ Network: READ-ONLY web   │               │
│  └──────────────────────────┘  └──────────────────────────┘               │
│                                                                             │
│  ┌──────────────────────────┐  ┌──────────────────────────┐               │
│  │ Numerical Agent (TASK-6) │  │ Evaluator (TASK-7)       │               │
│  ├──────────────────────────┤  ├──────────────────────────┤               │
│  │ Model: gpt-5.3-codex     │  │ Model: gpt-6-sol         │               │
│  │ Thinking: Med/High       │  │ Thinking: High           │               │
│  │ Shell: RESTRICTED        │  │ Shell: NO                │               │
│  │ Read: Snapshot + Codes/  │  │ Read: Proposals, code    │               │
│  │ Write: Codes/, Figures/  │  │ Write: NO                │               │
│  │ Network: NO              │  │ Network: READ-ONLY web   │               │
│  │ Exec: Approved only      │  │ Exec: NO                 │               │
│  │ PKG Install: NO          │  │ PKG Install: NO          │               │
│  └──────────────────────────┘  └──────────────────────────┘               │
│                                                                             │
│  ┌──────────────────────────────────────────────────────────┐              │
│  │ Writer (TASK-8) — ONLY ROLE WITH WRITE ACCESS           │              │
│  ├──────────────────────────────────────────────────────────┤              │
│  │ Model: claude-sonnet-5                                   │              │
│  │ Thinking: Medium-High                                    │              │
│  │ Shell: RESTRICTED (LaTeX build only, approved cmd)       │              │
│  │ Read: Approved proposals, numerical artifacts            │              │
│  │ Write: Isolated worktree ONLY (not live project)         │              │
│  │ Build: latexmk (documented, verified before handoff)     │              │
│  │ Network: NO                                              │              │
│  │ Manual integration: YES (no auto-merge)                  │              │
│  └──────────────────────────────────────────────────────────┘              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘


Data Flow:
──────────

1. COORDINATOR reads snapshot → dispatches PREFLIGHT checks
   ↓ (approved)
2. [TEXT REVIEWER & COSMETICS REVIEWER] run in parallel on snapshot
   ├→ Send prose/novelty findings to WRITER & RESEARCHER
   ├→ Send figure/spacing findings to WRITER
   ↓ (if issues found)
3. RESEARCHER investigates gaps, proposes improvements
   ↓ (proposals ready)
4. [NUMERICAL AGENT designs experiment] (if needed)
   ↓ (design ready)
5. [RESEARCHER & NUMERICAL AGENT] wait for EVALUATOR approval
   ↓ (evaluator approves)
6. WRITER integrates findings in isolated worktree
   ├→ Compiles with documented build command
   ├→ Resolves citations/references
   ↓ (build successful)
7. COORDINATOR verifies patch
   ├→ Reruns numerical experiments in clean sandbox
   ├→ Rebuilds from snapshot
   ├→ Rerun Text & Cosmetics Reviewers on final PDF
   ↓ (all checks pass)
8. HUMAN approves diff & PDF
   ↓ (approved)
9. RELEASE copies verified worktree to Project/AI-Versions/


Security Guarantees:
──────────────────

✓ No model gets unrestricted shell access
✓ No package installations during run
✓ No network access except Researcher/Evaluator (read-only, approved web only)
✓ No host home directory exposure
✓ No Pi credentials in worker sandboxes (use Parley proxy)
✓ All writes restricted to role-specific disposable areas
✓ Live project read-only except Writer (isolated worktree)
✓ Numerical artifacts isolated from live project before verification
✓ All changes must pass independent verification before merge
✓ Archive happens AFTER human approval, never before
```

## Backlog Task Dependency Graph

```
         ┌──────────────────────┐
         │    TASK-1: Setup     │ (⚙️  Infrastructure)
         │ Configure extension  │
         └──────────┬───────────┘
                    │
         ┌──────────▼───────────┐
         │   TASK-2: Preflight  │ (🚪 Gate 1)
         │ Snapshot & baseline  │
         └──────────┬───────────┘
                    │
       ┌────────────┼────────────┐
       │            │            │
       ▼            ▼            ▼
 ┌──────────┐  ┌──────────┐  ┌──────────────────┐
 │ TASK-3   │  │ TASK-4   │  │ Conditional Path │
 │ Text Rev │  │ Cosmetic │  │                  │
 │ (parallel)   │ (parallel)  │ Only if findings │
 └────┬────┘    └────┬─────┘  └────────────────┘
      │              │              │
      │              │              ▼
      │              │        ┌──────────────┐
      │              │        │  TASK-5      │
      │              │        │ Researcher   │
      │              │        │ (conditional)│
      │              │        └────┬─────────┘
      │              │             │
      │              │             ▼
      │              │        ┌──────────────┐
      │              │        │  TASK-6      │
      │              │        │ Numerical    │
      │              │        │ (if needed)  │
      │              │        └────┬─────────┘
      │              │             │
      │              │    ┌────────┘
      │              │    │
      │              └────┼────────────────┐
      │                   │                │
      │                   ▼                ▼
      │              ┌──────────┐    ┌──────────────┐
      │              │ TASK-7   │    │ Both done    │
      │              │Evaluator │    │              │
      │              └────┬─────┘    └──────────────┘
      │                   │
      └───────────────────┼───────────────────┐
                          │                   │
                          ▼                   ▼
                     ┌──────────────────────────┐
                     │     TASK-8: Writer       │ (⚙️  Synthesis)
                     │ Integrate & compile      │
                     └──────────┬───────────────┘
                                │
                     ┌──────────▼──────────┐
                     │  TASK-9: Verify     │ (🚪 Gate 2)
                     │ Final checks & PDF  │
                     └──────────┬──────────┘
                                │
                     ┌──────────▼──────────┐
                     │ TASK-10: Release    │ (📦 Terminal)
                     │ Archive to AI-Vers  │
                     └─────────────────────┘
```

## Model Selection Rationale

| Role | Model | Thinking | Why |
|------|-------|----------|-----|
| **Coordinator** | gpt-5.4-mini | Low | Routing work and enforcing gates; not correctness-critical |
| **Text Reviewer** | claude-sonnet-5 | Medium | Careful prose critique; narrative assessment |
| **Cosmetics** | gemini-3.1-pro | Medium | Visual inspection of figures and page layout |
| **Researcher** | claude-opus-5-5 | High | Mathematical derivation and literature synthesis |
| **Numerical** | gpt-5.3-codex | Med/High | Reproducible code, plot generation, experiment design |
| **Evaluator** | gpt-6-sol | High | Independent verification; cross-family consistency checks |
| **Writer** | claude-sonnet-5 | Med-High | Controlled revision with careful prose integration |

## Monitoring & Troubleshooting

### Check Status
```bash
backlog task list --status "In Progress" --plain  # Current work
backlog task list --status "Done" --plain          # Completed stages
backlog task search "critical" --plain             # Issues/escalations
```

### View Task Dependencies
```bash
backlog task view TASK-8 --plain  # Shows what blocks Writer
```

### Track Findings Flow
```bash
# Text Reviewer finding routed to Researcher
backlog task edit TASK-5 --comment "Source: TASK-3 finding about novelty on page 5"

# Evaluator blocks Writer until resolved
backlog task edit TASK-8 --comment "Blocked: Awaiting TASK-7 evaluation of TASK-5 proposal"
```
