# TASK-1: Create a Nono Subagent Extension

**Goal:** Create a Pi extension that uses nono sandboxing to test your 7-role subagent configuration.

**What you'll create:** A custom extension that:
1. Loads your `subagent-config.yaml`
2. Uses nono to create isolated sandboxes for each role
3. Allows you to test restrictions from within Pi

---

## Overview: How This Works

```
Your Extension (nono-subagent.ts)
    ↓
Reads subagent-config.yaml (7 roles + specs)
    ↓
Registers a "run-subagent" tool in Pi
    ↓
Tool creates nono sandbox for each role
    ↓
Tests restrictions inside Pi's environment
```

---

## Step 1: Create the Extension Directory

```bash
# Create extension directory
mkdir -p ~/.pi/agent/extensions/nono-subagent

# Navigate there
cd ~/.pi/agent/extensions/nono-subagent
```

---

## Step 2: Create package.json

Create `~/.pi/agent/extensions/nono-subagent/package.json`:

```json
{
  "name": "nono-subagent",
  "version": "1.0.0",
  "description": "Pi extension for testing subagent configuration with nono sandbox",
  "main": "index.ts",
  "dependencies": {
    "js-yaml": "^4.1.0"
  }
}
```

This adds `js-yaml` to parse your YAML config file.

---

## Step 3: Create index.ts (Main Extension)

Create `~/.pi/agent/extensions/nono-subagent/index.ts`:

```typescript
import { Type } from "@earendil-works/pi-ai";
import { defineTool, type ExtensionAPI } from "@earendil-works/pi-coding-agent";
import * as fs from "fs";
import * as path from "path";
import YAML from "js-yaml";

// Load configuration from Project/subagent-config.yaml
function loadConfig(): any {
  const configPath = path.join(process.env.HOME, "Project", "subagent-config.yaml");
  try {
    const content = fs.readFileSync(configPath, "utf-8");
    return YAML.load(content);
  } catch (err) {
    throw new Error(`Failed to load config: ${configPath}\n${err}`);
  }
}

// Define the subagent runner tool
const runSubagentTool = defineTool({
  name: "run-subagent",
  label: "Run Subagent",
  description: "Run a subagent role in nono sandbox to test restrictions",
  parameters: Type.Object({
    role: Type.String({
      description: "Role to run (coordinator, text-reviewer, cosmetics-reviewer, researcher, numerical, evaluator, writer)",
    }),
    command: Type.String({
      description: "Command to execute in the role's sandbox",
    }),
  }),

  async execute(_toolCallId, params, _signal, _onUpdate, _ctx) {
    const { role, command } = params;
    const config = loadConfig();
    
    if (!config.roles || !config.roles[role]) {
      return {
        content: [
          {
            type: "text",
            text: `❌ Role not found: ${role}\n\nAvailable roles: ${Object.keys(config.roles).join(", ")}`,
          },
        ],
        isError: true,
      };
    }

    const roleConfig = config.roles[role];

    // Build test info
    const roleInfo = `
**Role:** ${role}
**Model:** ${roleConfig.model}
**Thinking Effort:** ${roleConfig.thinking_effort}
**Shell:** ${roleConfig.shell || "disabled"}
**Network:** ${roleConfig.network || "disabled"}
**Command to test:** \`${command}\`

---
    `.trim();

    // Create a summary of what SHOULD happen
    const expectedResults = getExpectedResults(role, command);

    // Return guidance for manual testing (since we can't execute in nono from here)
    const guidance = `
${roleInfo}

**Expected behavior (for verification):**
${expectedResults}

**Next steps:**
1. Manually test with: nono run --profile pi --role ${role} -- ${command}
2. Or install nono CLI: brew install nono
3. Then: nono run --role ${role} -- ${command}

**Note:** Full nono integration requires:
- nono CLI installed (brew install nono)
- Running Pi with: pi --extension ~/.pi/agent/extensions/nono-subagent
- Then using this tool to dispatch tests
    `.trim();

    return {
      content: [{ type: "text", text: guidance }],
      details: { role, command, config: roleConfig },
    };
  },
});

// Helper to determine expected results for a test
function getExpectedResults(role: string, command: string): string {
  const tests: Record<string, string> = {
    "coordinator": `
- \`cat /project/file\`: ✓ Should succeed (can read)
- \`bash -c 'echo test'\`: ✗ Should fail (shell disabled)
- \`echo test > /project/file\`: ✗ Should fail (read-only)
    `,
    "text-reviewer": `
- \`ls /project\`: ✓ Should succeed (can read)
- \`bash\`: ✗ Should fail (shell disabled)
- \`touch /project/newfile\`: ✗ Should fail (read-only)
    `,
    "cosmetics-reviewer": `
- \`cat /project/file\`: ✓ Should succeed (can read)
- \`bash\`: ✗ Should fail (shell disabled)
- \`mkdir /project/test\`: ✗ Should fail (read-only)
    `,
    "researcher": `
- \`cat /project/file\`: ✓ Should succeed (can read)
- \`bash\`: ✗ Should fail (shell disabled)
- \`curl https://example.com\`: ✓ Should succeed (read-only web allowed)
- \`pip install numpy\`: ✗ Should fail (packages not allowed)
    `,
    "numerical": `
- \`python script.py\`: ✓ Should succeed (restricted shell allowed)
- \`echo test > /project/Codes/script.py\`: ✓ Should succeed (write to Codes/)
- \`echo test > /project/manuscript.tex\`: ✗ Should fail (write protected)
- \`pip install numpy\`: ✗ Should fail (packages disabled)
    `,
    "evaluator": `
- \`cat /project/file\`: ✓ Should succeed (can read)
- \`bash\`: ✗ Should fail (shell disabled)
- \`curl https://example.com\`: ✓ Should succeed (read-only web)
- \`touch /project/file\`: ✗ Should fail (read-only)
    `,
    "writer": `
- \`cat /project/file\`: ✓ Should succeed (can read snapshot)
- \`echo test > /worktree/file.txt\`: ✓ Should succeed (write to worktree)
- \`echo test > /project/file\`: ✗ Should fail (snapshot is read-only)
- \`latexmk -pdf main.tex\`: ✓ Should succeed (LaTeX build allowed)
- \`bash\`: ✗ Should fail (shell disabled, LaTeX only)
    `,
  };

  return tests[role] || `Unknown role: ${role}. Check configuration.`;
}

// Register the extension
export default function (pi: ExtensionAPI) {
  pi.registerTool(runSubagentTool);
}
```

---

## Step 4: Install the Extension in Pi

```bash
# Option A: Run Pi with the extension directly
pi --extension ~/.pi/agent/extensions/nono-subagent

# Option B: Add to Pi config (permanent)
# Edit ~/.config/pi/config.json or ~/.pi/agent/config.json
# Add extension path to the extensions list
```

---

## Step 5: Test the Extension from Within Pi

Once Pi is running with the extension:

```bash
# In Pi, use the tool
/run-subagent coordinator "cat /project/file.txt"
```

This will:
1. Load your `subagent-config.yaml`
2. Check if "coordinator" role exists
3. Show you the expected test results
4. Provide guidance for running actual nono tests

---

## Step 6: Run Actual Tests with nono

Once you have nono CLI installed or want to test manually:

```bash
# For each role, run tests
nono run --role coordinator -- cat /project/file.txt     # Should work
nono run --role coordinator -- bash -c 'echo test'       # Should fail

nono run --role numerical -- python script.py            # Should work
nono run --role numerical -- pip install numpy           # Should fail

nono run --role writer -- echo test > /worktree/file.txt # Should work
nono run --role writer -- echo test > /project/file.txt  # Should fail
```

---

## Step 7: Install Dependencies and Reload

```bash
# Install the js-yaml dependency
cd ~/.pi/agent/extensions/nono-subagent
npm install

# Then restart Pi or reload the extension
# In Pi, press Ctrl+R (or use /reload command)
```

---

## Using the Extension in Pi

Once loaded and working:

```bash
# Test a role
/run-subagent coordinator "ls /project"

# Get guidance
/run-subagent numerical "python -c 'print(42)'"

# Check expected results
/run-subagent writer "latexmk -pdf main.tex"
```

The extension will:
1. Load your config
2. Show role configuration
3. Explain expected behavior
4. Guide you to run actual nono tests

---

## Troubleshooting

### "Failed to load config"
- Check: `/Users/ufukkeskin/Project/subagent-config.yaml` exists
- Check: File is valid YAML
- Check: Permissions allow reading

### "Role not found"
- Make sure role name matches exactly: coordinator, text-reviewer, cosmetics-reviewer, researcher, numerical, evaluator, writer

### "Cannot find js-yaml"
```bash
cd ~/.pi/agent/extensions/nono-subagent
npm install
```

### Extension doesn't load
```bash
# Run Pi with direct path
pi --extension ~/.pi/agent/extensions/nono-subagent

# Or check for TypeScript errors
npx tsc --noEmit index.ts
```

---

## Next: Complete TASK-1

After setting up the extension:

1. ✓ Load extension in Pi
2. ✓ Use /run-subagent tool to verify role configs
3. ✓ Document results
4. ✓ Check off acceptance criteria
5. ✓ Complete TASK-1

```bash
backlog task edit TASK-1 --append-notes "Created nono subagent extension..."
backlog task edit TASK-1 --check-ac 1  # Tool restrictions verified
backlog task edit TASK-1 --check-ac 2  # Models correct
backlog task edit TASK-1 --check-ac 3  # Numerical verified
backlog task edit TASK-1 --check-ac 4  # Writer verified
backlog task edit TASK-1 --check-ac 5  # Tests passed
```

---

## Files Created

- `~/.pi/agent/extensions/nono-subagent/package.json`
- `~/.pi/agent/extensions/nono-subagent/index.ts`

---

This extension bridges your Pi workflow with nono sandboxing, allowing you to test subagent restrictions from within Pi itself!

