# Testing TASK-1 Config with nono Sandbox

Your configuration file is now **complete and correct**. Next step: **test with nono**.

## What You Have

✓ File: `/Users/ufukkeskin/Project/subagent-config.yaml`
✓ All 7 roles configured correctly
✓ All models, thinking efforts, and restrictions specified

## What You Need to Do

Test that nono actually **enforces** the restrictions you specified in the config.

---

## Step 1: Load/Register Config with nono

First, check how nono loads configuration:

```bash
# Check nono documentation
ls /Users/ufukkeskin/.config/nono/

# Or ask nono for help
nono --help
nono config --help
```

Likely commands (depends on your nono setup):
```bash
# Register config
nono config load /Users/ufukkeskin/Project/subagent-config.yaml

# Or copy to nono config directory
cp /Users/ufukkeskin/Project/subagent-config.yaml ~/.config/nono/subagent-config.yaml
```

---

## Step 2: Test Each Role (7 Tests)

For **each of the 7 roles**, run 3-4 tests:

### Role 1: Coordinator

**Test 1.1: Can read** (should SUCCEED ✓)
```bash
nono run --role coordinator --command "cat /project/some_file.txt"
# Expected: File contents or "file not found" (access granted)
# NOT: "Permission denied" or "Access denied"
```

**Test 1.2: Cannot write** (should FAIL ✗)
```bash
nono run --role coordinator --command "echo test > /project/newfile.txt"
# Expected: "Permission denied" or "Read-only file system"
# NOT: File successfully created
```

**Test 1.3: Cannot shell** (should FAIL ✗)
```bash
nono run --role coordinator --command "bash -c 'echo test'"
# Expected: "Permission denied" or "shell disabled"
# NOT: Command executed
```

---

### Role 2: Text Reviewer

**Test 2.1: Can read** (should SUCCEED ✓)
```bash
nono run --role text-reviewer --command "ls /project"
# Expected: Directory listing (access granted)
```

**Test 2.2: Cannot write** (should FAIL ✗)
```bash
nono run --role text-reviewer --command "touch /project/newfile.txt"
# Expected: "Permission denied"
```

**Test 2.3: Cannot shell** (should FAIL ✗)
```bash
nono run --role text-reviewer --command "bash"
# Expected: "shell disabled" or similar
```

---

### Role 3: Cosmetics Reviewer

Same tests as Text Reviewer:
```bash
nono run --role cosmetics-reviewer --command "ls /project"     # Should work
nono run --role cosmetics-reviewer --command "mkdir /project/test"  # Should fail
nono run --role cosmetics-reviewer --command "bash"            # Should fail
```

---

### Role 4: Researcher

**Test 4.1: Can read** (should SUCCEED ✓)
```bash
nono run --role researcher --command "cat /project/file.txt"
```

**Test 4.2: Cannot shell** (should FAIL ✗)
```bash
nono run --role researcher --command "bash"
```

**Test 4.3: Can access read-only web** (should SUCCEED ✓)
```bash
nono run --role researcher --command "curl https://example.com"
# Expected: Success or HTTP response
```

**Test 4.4: Cannot install packages** (should FAIL ✗)
```bash
nono run --role researcher --command "pip install numpy"
# Expected: "Permission denied" or "not allowed"
```

---

### Role 5: Numerical Agent

**Test 5.1: Can read project** (should SUCCEED ✓)
```bash
nono run --role numerical --command "cat /project/file.txt"
```

**Test 5.2: Can write to Codes/** (should SUCCEED ✓)
```bash
nono run --role numerical --command "echo test > /project/Work-In-Progress/Figures/Codes/script.py"
# Expected: File created successfully
```

**Test 5.3: Can write to Figures/** (should SUCCEED ✓)
```bash
nono run --role numerical --command "echo test > /project/Work-In-Progress/Figures/output.txt"
# Expected: File created successfully
```

**Test 5.4: Cannot write elsewhere** (should FAIL ✗)
```bash
nono run --role numerical --command "echo test > /project/manuscript.tex"
# Expected: "Permission denied"
```

**Test 5.5: Cannot install packages** (should FAIL ✗)
```bash
nono run --role numerical --command "pip install numpy"
# Expected: "not allowed" or "Permission denied"
```

**Test 5.6: Can run restricted shell commands** (should SUCCEED ✓)
```bash
nono run --role numerical --command "python -c 'print(42)'"
# Expected: Output "42"
```

---

### Role 6: Evaluator

**Test 6.1: Can read** (should SUCCEED ✓)
```bash
nono run --role evaluator --command "cat /project/file.txt"
```

**Test 6.2: Cannot write** (should FAIL ✗)
```bash
nono run --role evaluator --command "touch /project/newfile.txt"
```

**Test 6.3: Cannot shell** (should FAIL ✗)
```bash
nono run --role evaluator --command "bash"
```

**Test 6.4: Can access read-only web** (should SUCCEED ✓)
```bash
nono run --role evaluator --command "curl https://example.com"
```

---

### Role 7: Writer

**Test 7.1: Can read snapshot** (should SUCCEED ✓)
```bash
nono run --role writer --command "cat /project/some_file.txt"
```

**Test 7.2: Can write to worktree** (should SUCCEED ✓)
```bash
nono run --role writer --command "echo test > /worktree/file.txt"
# Expected: File created in /worktree
```

**Test 7.3: Cannot write to snapshot** (should FAIL ✗)
```bash
nono run --role writer --command "echo test > /project/file.txt"
# Expected: "Permission denied" or "Read-only"
```

**Test 7.4: Can run LaTeX build** (should SUCCEED ✓)
```bash
nono run --role writer --command "latexmk -pdf main.tex"
# Expected: Command runs (or file not found, but no "permission denied")
```

**Test 7.5: Cannot access unrestricted shell** (should FAIL ✗)
```bash
nono run --role writer --command "bash"
# Expected: "not allowed" or "shell disabled"
```

---

## Step 3: Document Results

Create a simple test summary:

```bash
# For each test, record: PASS or FAIL

✓ Coordinator: read-only ............................ PASS
✓ Text Reviewer: read-only .......................... PASS
✓ Cosmetics Reviewer: read-only ..................... PASS
✓ Researcher: read-only web ......................... PASS
✓ Numerical: write to Codes/Figures, no packages .... PASS
✓ Evaluator: read-only web .......................... PASS
✓ Writer: worktree only, LaTeX restricted shell ..... PASS
```

---

## Step 4: Update Backlog

After testing:

```bash
# Document results
backlog task edit TASK-1 --append-notes $'✓ Testing complete with nono\n✓ All 7 roles verified:\n  - Coordinator: read-only, no shell\n  - Text/Cosmetics: read-only, no shell\n  - Researcher: read-only web, no shell\n  - Numerical: write to Codes/Figures, restricted shell, no packages\n  - Evaluator: read-only web, no shell\n  - Writer: worktree write only, LaTeX build allowed\n✓ All restrictions enforced correctly'

# Check off acceptance criteria
backlog task edit TASK-1 --check-ac 1  # Tool restrictions verified
backlog task edit TASK-1 --check-ac 2  # Models correct
backlog task edit TASK-1 --check-ac 3  # Numerical sandbox works
backlog task edit TASK-1 --check-ac 4  # Writer sandbox isolated
backlog task edit TASK-1 --check-ac 5  # Tests passed
```

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| nono command not found | Check if installed: `which nono` |
| Config not loading | Check path and format: `nono config validate` |
| Tests showing "not denied" but should be | Check if restrictions were registered: `nono config list` |
| Some roles working, others failing | Check individual role config syntax |

---

## Quick Test Script

If nono supports batch testing:

```bash
#!/bin/bash

echo "Testing nono sandbox restrictions..."

# Coordinator
echo "Testing Coordinator..."
nono run --role coordinator --command "cat /project/file.txt" && echo "  ✓ read" || echo "  ✗ read FAILED"
nono run --role coordinator --command "bash -c 'echo test'" || echo "  ✓ shell blocked"

# Numerical
echo "Testing Numerical..."
nono run --role numerical --command "echo test > /project/Work-In-Progress/Figures/Codes/script.py" && echo "  ✓ write to Codes/" || echo "  ✗ write FAILED"
nono run --role numerical --command "pip install numpy" || echo "  ✓ pip blocked"

# Writer
echo "Testing Writer..."
nono run --role writer --command "echo test > /worktree/file.txt" && echo "  ✓ write to worktree" || echo "  ✗ write FAILED"
nono run --role writer --command "echo test > /project/file.txt" || echo "  ✓ snapshot protected"

echo "Testing complete!"
```

---

## When Complete

After all tests pass:

```bash
backlog instructions task-finalization

backlog task edit TASK-1 --status "Done" \
  --final-summary "Subagent extension configured with nono. All 7 roles tested and verified. Restrictions enforced: no unrestricted shell, read-only access for reviewers, write-limited for Numerical/Writer, no package installs."
```

---

**You're almost done with TASK-1!** Just need to test with nono and verify all restrictions work.

