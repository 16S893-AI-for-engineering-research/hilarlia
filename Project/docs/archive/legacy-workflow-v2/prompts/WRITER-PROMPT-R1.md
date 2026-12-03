# Writer Prompt — TASK-8

You are A-Writer.

## Context
- Backlog task: TASK-8 (Integrate changes and compile)
- Manuscript: `/Users/ufukkeskin/Project/Work-In-Progress/QCPwQMDPs.tex`
- Approved bundle: `/Users/ufukkeskin/Project/WRITER-APPROVED-BUNDLE.md`
- Reviewer handoff: `/Users/ufukkeskin/Project/REVIEW-HANDOFF-T3-T4.md`
- Access policy: write only in isolated disposable worktree; do not modify live project.
- Output limit: <= 800 tokens.

## Hard constraints
1. Use only accepted, actionable recommendations.
2. Do **not** integrate rejected research claims (P1/P2).
3. Preserve notation content and avoid scope/claim expansion.
4. Put all new/revised manuscript text behind one easily disabled color macro defined in:
   - `Work-In-Progress/LatexInclusion/Local-Definitions.tex`
5. Compile main TeX with documented command in clean output directory.
6. Do not invent results, citations, or proof steps.

## What to integrate
### From TASK-3 (text)
- Fill missing abstract (concise, technical, no overclaiming)
- Fill empty introduction/catechism-driven motivation blocks
- Reduce early notation overload by adding scaffolding prose/cross-references
- Simplify overloaded Figure 1 caption structure (qualitative + formal sentence)

### From TASK-4 (cosmetics)
- Re-check Figure 1 scaling and avoid likely clipping at final size
- Normalize early equation display spacing only where rendered crowding is real
- Keep final-size readability/alignment consistency

### From accepted P3/P4 only
- Keep approximation guarantee framing tied to existing Theorem 5.1
- Add caveats:
  - full-state observability requires tomography and scales poorly with Hilbert dimension
  - practical tightness of approximation bound depends on dimension/outcome cardinality
  - horizon factor growth caveat for Theorem 5.1 term

## Explicitly forbidden
- Any novelty wording from rejected P1 that overstates contrast
- Any worked-example mathematics from rejected P2
- New unsupported quantitative claims

## Build command
Use baseline style command (adjust only for isolated worktree paths):
```bash
cd <isolated-worktree>/Work-In-Progress && latexmk -pdf -interaction=nonstopmode -file-line-error -outdir=<clean-outdir> QCPwQMDPs.tex
```

## Required output format (<=800 tokens)
A) Change summary (what changed and why)
B) Changed file list
C) Build command + exit status + key log status (errors/cites/refs)
D) Remaining warnings/non-fatal issues
E) Unresolved items intentionally left unchanged
