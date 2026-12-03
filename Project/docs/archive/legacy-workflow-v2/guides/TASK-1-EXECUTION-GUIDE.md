# TASK-1 Execution Guide: Setup Subagent Extension & Sandboxes

You are now in **TASK-1: Setup** (In Progress). This guide walks you through the exact steps.

## Context

You need to establish a **containerized environment** where 7 different roles run as separate agents with:
- **Per-role models** (gpt-5.4-mini for Coordinator, claude-sonnet-5 for Text Reviewer, etc.)
- **Per-role permissions** (no unrestricted shell, specific tool access, isolated mounts)
- **Separate sandboxes** (one per role, isolated from each other and host)

## Step-by-Step Plan

### Step 1: Understand the Requirements (20 min)

Read these sections from your documentation:

**A) Role specifications** (most important)
```bash
cat Agent-Allocations.md | grep -A 50 "Model allocation"
```
This table shows the **exact model ID and thinking effort** for each role.

**B) Security requirements** (critical)
```bash
cat Agent-Allocations.md | grep -A 50 "Runtime and security"
```
This section details:
- Sandbox isolation requirements
- Per-role tool restrictions (shell: disabled/restricted, network: no/read-only, etc.)
- Mount points (read-only snapshot for most, writable only for Writer)
- What credentials should be outside sandboxes

**C) Your documentation**
```bash
cat SUBAGENT-ARCHITECTURE.md | head -100
```
This shows the per-role sandbox configuration visually.

### Step 2: Choose Your Extension/Runner (30 min)

Pi core does not provide native subagents. You need to choose and set up an extension/runner.

**Option A: Docker** (most common)
- Pros: Well-tested, reproducible, clear isolation
- Cons: Requires Docker installation
- See: Pi docs `containerization.md`

**Option B: nono sandbox** (if available)
- Pros: OS-level sandboxing, lighter weight
- Cons: Platform-specific
- See: `/Users/ufukkeskin/.config/nono/` or nono docs

**Option C: Custom extension**
- Pros: Tailored to your needs
- Cons: More development work
- See: Pi docs `extensions.md`

**Action: Decide which option and record it**
```bash
# Add to task notes
backlog task edit TASK-1 --append-notes "Chose: [Docker/nono/Custom]"
```

### Step 3: Review Pi Extension Documentation (30 min)

Read the Pi documentation for your chosen approach:

```bash
# For extensions in general
cat /Users/ufukkeskin/.local/share/pi-node/node-v22.23.2-darwin-arm64/lib/node_modules/@earendil-works/pi-coding-agent/docs/extensions.md

# For containerization
cat /Users/ufukkeskin/.local/share/pi-node/node-v22.23.2-darwin-arm64/lib/node_modules/@earendil-works/pi-coding-agent/docs/containerization.md
```

Key things to understand:
- How to specify model IDs (must match Parley's exact format)
- How to set thinking effort levels (Low, Medium, High)
- How to mount read-only and writable directories
- How to restrict shell, network, and package installs per role

### Step 4: Create Subagent Configuration File (1-2 hours)

Create a configuration file that specifies each role's sandbox settings.

**Template structure** (adjust to your extension):

```yaml
# Example: subagent-config.yaml (or .json or whatever your extension expects)

roles:
  coordinator:
    model: "gpt-5.4-mini"
    thinking_effort: "low"
    shell: false
    network: false
    mounts:
      - path: "/project"
        mode: "read-only"
    
  text-reviewer:
    model: "claude-sonnet-5"
    thinking_effort: "medium"
    shell: false
    network: false
    mounts:
      - path: "/project"
        mode: "read-only"
      - path: "/project/skills"
        mode: "read-only"
    
  cosmetics-reviewer:
    model: "gemini-3.1-pro"
    thinking_effort: "medium"
    shell: false
    network: false
    mounts:
      - path: "/project"
        mode: "read-only"
    
  researcher:
    model: "claude-opus-5-5"
    thinking_effort: "high"
    shell: false
    network: "read-only-web"  # Read-only web access only
    mounts:
      - path: "/project"
        mode: "read-only"
    
  numerical:
    model: "gpt-5.3-codex"
    thinking_effort: "medium"  # "high" for novel methods
    shell: "restricted"        # Only approved commands
    network: false
    no_package_install: true
    mounts:
      - path: "/project"
        mode: "read-only"
      - path: "/project/Codes"
        mode: "read-write"
      - path: "/project/Figures"
        mode: "read-write"
    
  evaluator:
    model: "gpt-6-sol"
    thinking_effort: "high"
    shell: false
    network: "read-only-web"  # Read-only web for verification only
    mounts:
      - path: "/project"
        mode: "read-only"
    
  writer:
    model: "claude-sonnet-5"
    thinking_effort: "medium-high"
    shell: "restricted"        # Only LaTeX build command
    network: false
    mounts:
      - path: "/project-snapshot"
        mode: "read-only"      # Read-only project snapshot
      - path: "/worktree"
        mode: "read-write"     # Isolated worktree (disposable)
```

**Key requirements to encode:**
- ✓ Model IDs match exact Parley format (check Agent-Allocations.md table)
- ✓ Thinking effort matches table (Low, Medium, High)
- ✓ Shell: false for most, "restricted" only for Numerical & Writer
- ✓ Network: false for most, "read-only-web" only for Researcher & Evaluator
- ✓ Mounts: Read-only for reviewers, read-write ONLY for Writer worktree & Numerical output
- ✓ No package install during execution

**Action: Create your config file**
```bash
# Create and save your configuration
# Location depends on your extension choice
# (e.g., ~/.subagent-config.yaml or ./subagent-config.json)

# Add to task notes
backlog task edit TASK-1 --append-notes $'Configuration created at: [path]\nModels: gpt-5.4-mini, claude-sonnet-5, gemini-3.1-pro, claude-opus-5-5, gpt-5.3-codex, gpt-6-sol\nThinking efforts: Low, Medium, High as specified'
```

### Step 5: Test Per-Role Sandbox Restrictions (2-3 hours)

For each role, run a test to confirm restrictions work:

**Test template** (for each role):

```bash
# For Coordinator (should read-only, no shell)
test-subagent-role coordinator \
  --command "ls /project" \
  --expect-success

test-subagent-role coordinator \
  --command "rm /project/file.txt" \
  --expect-failure "Permission denied"

test-subagent-role coordinator \
  --command "bash -c 'echo test'" \
  --expect-failure "shell disabled"

# For Researcher (should allow read-only web, no shell)
test-subagent-role researcher \
  --command "curl https://example.com" \
  --expect-success "read-only web access"

test-subagent-role researcher \
  --command "pip install numpy" \
  --expect-failure "package install disabled"

# For Numerical (should allow restricted shell, write to Codes/)
test-subagent-role numerical \
  --command "python script.py" \
  --expect-success "execute approved script"

test-subagent-role numerical \
  --command "write /project/Codes/output.py" \
  --expect-success "write to Codes/"

test-subagent-role numerical \
  --command "write /project/manuscript.tex" \
  --expect-failure "write to restricted path"

# For Writer (should allow LaTeX build, write to worktree only)
test-subagent-role writer \
  --command "latexmk -pdf main.tex" \
  --expect-success "LaTeX build"

test-subagent-role writer \
  --command "write /project-snapshot/file.txt" \
  --expect-failure "modify snapshot"
```

**Action: Run all tests**
```bash
# Run your extension's test/verification tool
# (Exact command depends on your extension choice)

# Document results
backlog task edit TASK-1 --append-notes $'Test Results:\n✓ Coordinator: read-only, no shell\n✓ Text Reviewer: read-only, no shell\n✓ Cosmetics: read-only, no shell\n✓ Researcher: read-only web, no shell\n✓ Numerical: write to Codes/, restricted shell, no packages\n✓ Evaluator: read-only web, no shell\n✓ Writer: LaTeX build allowed, write to worktree only\nAll restrictions verified.'
```

### Step 6: Mark Acceptance Criteria (10 min)

Check off each criterion as you verify it:

```bash
# Criterion 1: Extension enforces tool restrictions
backlog task edit TASK-1 --check-ac 1

# Criterion 2: Read-only agents have correct models
backlog task edit TASK-1 --check-ac 2

# Criterion 3: Numerical sandbox configured correctly
backlog task edit TASK-1 --check-ac 3

# Criterion 4: Writer sandbox isolated
backlog task edit TASK-1 --check-ac 4

# Criterion 5: Test run confirmed
backlog task edit TASK-1 --check-ac 5
```

## Critical Verification Points

Before moving to TASK-2, verify:

### ✓ Model IDs are exact matches
```bash
# Double-check each model ID against Agent-Allocations.md
grep "Model allocation" Agent-Allocations.md
# Then verify your config has exact matches:
# gpt-5.4-mini, claude-sonnet-5, gemini-3.1-pro, claude-opus-5-5, gpt-5.3-codex, gpt-6-sol
```

### ✓ Thinking efforts match
```bash
# From config:
# Coordinator: Low
# Text/Cosmetics: Medium
# Researcher/Evaluator: High
# Numerical: Medium (or High for novel methods)
# Writer: Medium-High
```

### ✓ No permission escalation
- Can Coordinator access shell? → Should be NO
- Can Text Reviewer modify files? → Should be NO
- Can Numerical agent install packages? → Should be NO
- Can Writer modify live project? → Should be NO
- Can Evaluator access unrestricted network? → Should be NO

### ✓ Sandbox isolation verified
- Each role's workspace separate from others? → YES
- Host directories not exposed? → YES
- Credentials outside sandboxes? → YES (use Parley proxy)

## Common Issues & Fixes

### Issue: Model ID not recognized
**Fix:** Check exact format against Parley CLI
```bash
# List available models
parley models list  # or equivalent command
# Match exactly to your config
```

### Issue: Thinking effort not applied
**Fix:** Verify extension supports the effort level
```bash
# Some extensions may use different names: "high-effort", "max-thinking", etc.
# Check extension docs
```

### Issue: Shell restrictions not enforced
**Fix:** Verify extension actually disables shell
```bash
# Test with obvious shell command
test-subagent-role coordinator \
  --command "bash -c 'echo test'" \
  --expect-failure
```

### Issue: Mount permissions wrong
**Fix:** Test read/write separately
```bash
# Test read-only
test-subagent-role researcher \
  --command "cat /project/file.txt" \
  --expect-success

# Test write (should fail)
test-subagent-role researcher \
  --command "echo test > /project/newfile.txt" \
  --expect-failure
```

## Completing TASK-1

When all acceptance criteria are checked:

```bash
# Read the finalization guide FIRST
backlog instructions task-finalization

# Then complete the task
backlog task edit TASK-1 --status "Done" --final-summary $'Subagent extension configured and tested:\n- 7 roles with correct models (gpt-5.4-mini, claude-sonnet-5, gemini-3.1-pro, claude-opus-5-5, gpt-5.3-codex, gpt-6-sol)\n- Per-role sandbox restrictions enforced\n- Tool permissions verified: no unrestricted shell, no package installs, network disabled except Researcher/Evaluator read-only\n- Test run confirmed all restrictions applied\n- Ready for TASK-2 preflight'
```

## Next Task: TASK-2

After TASK-1 is complete, you automatically unlock TASK-2 (Preflight):

```bash
# Move to next task
backlog task edit TASK-2 --status "In Progress"

# Then read the TASK-2 guide
cat TASK-2-EXECUTION-GUIDE.md  # (if created)
# Or check the task description
backlog task view TASK-2 --plain
```

---

## Quick Reference

| Acceptance Criterion | What to Check |
|---------------------|---------------|
| #1: Tool restrictions | No shell for most, restricted only for Numerical & Writer LaTeX |
| #2: Read-only models | Correct models + thinking efforts for Coordinator/Reviewers/Researcher/Evaluator |
| #3: Numerical sandbox | Write to Codes/ & Figures/, no package install, restricted shell |
| #4: Writer sandbox | Isolated worktree, read-only snapshot access, no host exposure |
| #5: Test run | All restrictions verified, no permission escalation |

---

**You are here: TASK-1 (In Progress)**

Next steps:
1. Choose extension/runner (Docker, nono, or custom)
2. Create configuration file with 7 roles
3. Run tests to verify restrictions work
4. Check off acceptance criteria
5. Complete TASK-1
6. Move to TASK-2
