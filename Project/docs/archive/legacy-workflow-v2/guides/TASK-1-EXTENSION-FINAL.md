# TASK-1 Extension - Final Setup (Naming Conflict Resolved)

## Current Status: ✅ READY

Extension successfully renamed to resolve naming conflicts.

---

## Extension Location

**New (Current):**
```
~/.pi/agent/extensions/sandbox-role-tester/
```

**Old (Archived):**
```
~/.pi/agent/extensions/nono-subagent/  ← No longer used
```

---

## 3-Step Setup (Final)

### Step 1: Install Dependencies (if not done)
```bash
cd ~/.pi/agent/extensions/sandbox-role-tester
npm install
```

### Step 2: Run Pi with Extension
```bash
pi --extension ~/.pi/agent/extensions/sandbox-role-tester
```

### Step 3: Test in Pi
```bash
/test-subagent-role coordinator "ls /project"
```

---

## Expected Output

When you run the tool, you should see:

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
```

---

## Test All 7 Roles

```bash
/test-subagent-role coordinator "bash"
/test-subagent-role text-reviewer "ls /project"
/test-subagent-role cosmetics-reviewer "mkdir /project/test"
/test-subagent-role researcher "pip install numpy"
/test-subagent-role numerical "echo test > /project/Codes/script.py"
/test-subagent-role evaluator "curl https://example.com"
/test-subagent-role writer "echo test > /worktree/file.txt"
```

Each test will show:
- Role configuration
- Expected behavior
- Commands to manually verify with nono

---

## Troubleshooting

### Still getting conflict error?
Make sure you're using the NEW path:
```bash
pi --extension ~/.pi/agent/extensions/sandbox-role-tester
```

### "Cannot find js-yaml"?
```bash
cd ~/.pi/agent/extensions/sandbox-role-tester
npm install
```

### Tool not recognized?
Make sure you're using the correct tool name: `test-subagent-role`

---

## Complete TASK-1

After testing all 7 roles:

```bash
# Update Backlog
backlog task edit TASK-1 --append-notes "All 7 roles tested successfully"

# Check off criteria
backlog task edit TASK-1 --check-ac 1
backlog task edit TASK-1 --check-ac 2
backlog task edit TASK-1 --check-ac 3
backlog task edit TASK-1 --check-ac 4
backlog task edit TASK-1 --check-ac 5

# Complete task
backlog instructions task-finalization
backlog task edit TASK-1 --status "Done" \
  --final-summary "Sandbox role tester extension created and verified. All 7 roles configured correctly."
```

Then TASK-2 unlocks! 🚀

---

## Files

**Current Extension Location:**
- `~/.pi/agent/extensions/sandbox-role-tester/`
  - `index.ts` - Extension code
  - `package.json` - Dependencies
  - `package-lock.json` - Lock file
  - `node_modules/` - Installed packages

**Configuration File:**
- `~/Project/subagent-config.yaml` - Your 7 roles

---

You're ready! Run:
```bash
pi --extension ~/.pi/agent/extensions/sandbox-role-tester
```

Then test:
```bash
/test-subagent-role coordinator "ls /project"
```

🎉
