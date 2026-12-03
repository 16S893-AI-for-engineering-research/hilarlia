# Verifier Prompt — TASK-9 Final Patch Review

You are the verifier for TASK-9.

## Inputs
- Manuscript: `/Users/ufukkeskin/Project/Work-In-Progress/QCPwQMDPs.tex`
- Writer-approved bundle: `/Users/ufukkeskin/Project/WRITER-APPROVED-BUNDLE.md`
- Reviewer handoff: `/Users/ufukkeskin/Project/REVIEW-HANDOFF-T3-T4.md`
- Preflight baseline report: `/Users/ufukkeskin/Project/.preflight-build-20261005-021804/preflight-report.txt`

## Scope checks (must pass)
1. Diff scope is limited to approved writer edits (no rejected P1/P2 claim integration).
2. No pre-abstract content violation and no notation-content removal.
3. Citations/refs: no unresolved citation/reference warnings.
4. Build in clean outdir succeeds.
5. PDF visual checks: figure clipping/legibility/equation spacing consistency.

## Build command
```bash
cd /Users/ufukkeskin/Project/Work-In-Progress && \
latexmk -pdf -interaction=nonstopmode -file-line-error \
-outdir=/Users/ufukkeskin/Project/.verify-build-<timestamp> QCPwQMDPs.tex
```

## Output format
A) Pass/Fail table for each scope check above
B) Exact build command + exit status + key log evidence
C) Changed-file list and out-of-scope findings (if any)
D) PDF inspection findings (page/figure/equation locations)
E) Final recommendation: GO / NO-GO
