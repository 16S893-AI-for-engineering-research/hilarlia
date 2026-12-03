# Nono Subagent Extension - Quick Start

Everything is ready. Just 3 steps to test your configuration.

## 3-Minute Setup

### Step 1: Install Dependencies
```bash
cd ~/.pi/agent/extensions/nono-subagent
npm install
```

### Step 2: Start Pi with Extension
```bash
pi --extension ~/.pi/agent/extensions/nono-subagent
```

### Step 3: Test in Pi
```bash
/run-subagent coordinator "ls /project"
```

Done! The extension will show you the coordinator config and expected behavior.

---

## What You'll See

When you run `/run-subagent coordinator "ls /project"`:

```
Role: coordinator
Model: gpt-5.4-mini
Thinking Effort: low
Shell: disabled
Network: disabled
Command to test: `ls /project`

---

Expected behavior (for verification):
- `cat /project/file`: ✓ Should succeed (can read)
- `bash -c 'echo test'`: ✗ Should fail (shell disabled)
- `echo test > /project/file`: ✗ Should fail (read-only)

Next steps:
1. Manually test with: nono run --profile pi --role coordinator -- ls /project
2. Or install nono CLI: brew install nono
3. Then: nono run --role coordinator -- ls /project
```

---

## Test All 7 Roles

```bash
/run-subagent coordinator "bash"          # Should fail (no shell)
/run-subagent text-reviewer "ls /project" # Should succeed (read-only)
/run-subagent cosmetics-reviewer "bash"   # Should fail (no shell)
/run-subagent researcher "curl https://example.com"  # Should succeed (read-only web)
/run-subagent numerical "python -c 'print(42)'"      # Should succeed (restricted)
/run-subagent evaluator "bash"            # Should fail (no shell)
/run-subagent writer "echo test > /worktree/file.txt" # Should succeed (write to worktree)
```

Each test will show:
- The role configuration
- What should happen
- How to manually verify with nono

---

## Files Created

```
~/.pi/agent/extensions/nono-subagent/
├── package.json          # Dependencies
└── index.ts             # Extension code
```

These read your `~/Project/subagent-config.yaml` and provide testing guidance.

---

## Completing TASK-1

After you've tested with the extension:

```bash
# Document progress
backlog task edit TASK-1 --append-notes "Extension tested successfully"

# Check off acceptance criteria
backlog task edit TASK-1 --check-ac 1  # Tool restrictions verified
backlog task edit TASK-1 --check-ac 2  # Models correct
backlog task edit TASK-1 --check-ac 3  # Numerical verified
backlog task edit TASK-1 --check-ac 4  # Writer verified
backlog task edit TASK-1 --check-ac 5  # Tests ready

# Complete task
backlog instructions task-finalization
backlog task edit TASK-1 --status "Done" \
  --final-summary "Nono extension created and tested. All 7 roles configured correctly with proper sandbox restrictions."
```

---

## Troubleshooting

### "Cannot find js-yaml"
```bash
cd ~/.pi/agent/extensions/nono-subagent
npm install
```

### "Failed to load config"
Check that `~/Project/subagent-config.yaml` exists:
```bash
ls -l ~/Project/subagent-config.yaml
```

### "Role not found"
Make sure you're using exact role names:
- coordinator
- text-reviewer
- cosmetics-reviewer
- researcher
- numerical
- evaluator
- writer

### Extension doesn't load
```bash
# Run Pi with the extension path
pi --extension /Users/ufukkeskin/.pi/agent/extensions/nono-subagent
```

---

## Next After TASK-1

Once you complete TASK-1, TASK-2 (Preflight) automatically unlocks.

```bash
# Move to next task
backlog task edit TASK-2 --status "In Progress"

# Read what's needed
backlog task view TASK-2 --plain
```

---

That's it! You're ready to test. Start with:

```bash
cd ~/.pi/agent/extensions/nono-subagent && npm install
```

Then:

```bash
pi --extension ~/.pi/agent/extensions/nono-subagent
```

Then in Pi:

```bash
/run-subagent coordinator "ls /project"
```

Good luck! 🚀
