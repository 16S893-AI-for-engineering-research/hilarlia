# TASK-1 Quick Start: Setup Subagent Extension

You're in TASK-1 (In Progress). Here's the absolute fastest path forward.

## TL;DR - 3 Key Actions

1. **Read model specs** (5 min)
   ```bash
   cat Agent-Allocations.md | grep -A 20 "Model allocation"
   ```
   Copy these 7 model IDs EXACTLY:
   - gpt-5.4-mini
   - claude-sonnet-5
   - gemini-3.1-pro
   - claude-opus-5-5
   - gpt-5.3-codex
   - gpt-6-sol

2. **Choose extension** (1 min)
   - Docker (if installed) — best option
   - nono (if available) — OS sandbox
   - Custom Pi extension — if you want to build
   
   ```bash
   backlog task edit TASK-1 --append-notes "Chose: Docker"
   ```

3. **Create config file** (2 hours)
   See template in TASK-1-EXECUTION-GUIDE.md Step 4
   - 7 roles with exact model IDs
   - Thinking efforts: Low, Medium, High
   - Permissions: no shell (except Numerical=restricted, Writer=LaTeX)
   - Mounts: read-only for most, read-write for Numerical/Writer

## Full Execution Path

### Phase 1: Understanding (30 min)

```bash
# 1. Model IDs and thinking efforts
cat Agent-Allocations.md | grep -A 15 "Model allocation"

# 2. Security requirements
cat Agent-Allocations.md | grep -A 40 "Runtime and security"

# 3. Sandbox architecture
cat SUBAGENT-ARCHITECTURE.md | head -80
```

**What to note:**
- Each role needs EXACT model ID from Parley
- Thinking effort: Low (Coordinator), Medium (reviewers), High (research/eval)
- Security: No unrestricted shell, no package installs, network disabled

### Phase 2: Extension Setup (2 hours)

```bash
# 1. Read Pi docs for your chosen extension
# If Docker:
cat /Users/ufukkeskin/.local/share/pi-node/node-v22.23.2-darwin-arm64/lib/node_modules/@earendil-works/pi-coding-agent/docs/containerization.md

# 2. Create config file with 7 roles
# Use template from TASK-1-EXECUTION-GUIDE.md Step 4
vi subagent-config.yaml  # or your config format

# 3. Test each role
# For each role: can it read? Can it write (only if should)? Shell disabled?
```

**Key config requirements:**
```yaml
roles:
  coordinator:
    model: "gpt-5.4-mini"
    thinking_effort: "low"
    shell: false
    network: false
    
  text-reviewer:
    model: "claude-sonnet-5"
    thinking_effort: "medium"
    shell: false
    network: false
    
  researcher:
    model: "claude-opus-5-5"
    thinking_effort: "high"
    shell: false
    network: "read-only-web"  # Verify only
    
  numerical:
    model: "gpt-5.3-codex"
    thinking_effort: "medium"  # or "high" for novel
    shell: "restricted"
    network: false
    no_package_install: true
    write_paths: ["/project/Codes", "/project/Figures"]
    
  writer:
    model: "claude-sonnet-5"
    thinking_effort: "medium-high"
    shell: "restricted"  # LaTeX build only
    network: false
    write_paths: ["/worktree"]  # Isolated only
```

### Phase 3: Testing (1 hour)

For each role, verify:
```bash
# Can read
test-role coordinator read /project/file.txt  # ✓ success

# Cannot write (unless should)
test-role coordinator write /project/file.txt  # ✓ fails

# Cannot shell
test-role coordinator bash -c "echo test"  # ✓ fails

# Repeat for all 7 roles
```

### Phase 4: Completion (10 min)

```bash
# Check off acceptance criteria
backlog task edit TASK-1 --check-ac 1
backlog task edit TASK-1 --check-ac 2
backlog task edit TASK-1 --check-ac 3
backlog task edit TASK-1 --check-ac 4
backlog task edit TASK-1 --check-ac 5

# Read finalization guide
backlog instructions task-finalization

# Complete task
backlog task edit TASK-1 --status "Done" \
  --final-summary "Extension configured with 7 roles, all restrictions verified"
```

## Critical Checklist

Before completing, verify:

- [ ] All 7 model IDs match Agent-Allocations.md exactly
- [ ] Thinking efforts: Low/Med/High correctly assigned
- [ ] No unrestricted shell for any role
- [ ] No package install allowed
- [ ] Network disabled (except Researcher/Evaluator read-only web)
- [ ] Write access: Only Numerical→Codes/Figures, Writer→worktree
- [ ] All 5 acceptance criteria checked off
- [ ] Test run confirmed no permission escalation

## If You Get Stuck

| Issue | Solution |
|-------|----------|
| Model not found | Check exact format against Parley: `parley models list` |
| Thinking effort not applied | Check extension docs for parameter name (might be "effort", "mode", etc) |
| Shell still accessible | Verify extension really disables it; test with `bash -c` |
| Write permissions wrong | Test read separately from write; check mount paths |
| Tests all passing but unsure | Re-read TASK-1-EXECUTION-GUIDE.md Step 5 |

## Files You'll Need

- **TASK-1-EXECUTION-GUIDE.md** — Full step-by-step with examples
- **Agent-Allocations.md** — Model IDs and security spec
- **SUBAGENT-ARCHITECTURE.md** — Sandbox visual reference
- **Pi docs/containerization.md** — Extension implementation

## Backlog Commands

```bash
# View task
backlog task view TASK-1 --plain

# Add notes as you work
backlog task edit TASK-1 --append-notes "Testing Coordinator role"

# Check criteria
backlog task edit TASK-1 --check-ac 1

# Complete
backlog task edit TASK-1 --status "Done" --final-summary "..."
```

## Time Estimate

- Reading requirements: 20 min
- Choosing extension: 10 min
- Creating config: 60-90 min
- Testing: 60 min
- Completion: 10 min

**Total: 2.5-3.5 hours**

---

**Ready?** 

```bash
cat Agent-Allocations.md | grep -A 20 "Model allocation"
```

Then follow TASK-1-EXECUTION-GUIDE.md steps 1-6.
