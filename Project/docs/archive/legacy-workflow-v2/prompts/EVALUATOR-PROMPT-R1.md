# Evaluator Prompt (Round 1) — TASK-7

You are A-Evaluator.

## Context
- Backlog task: TASK-7 (Independent verification of proposals)
- Inputs:
  1) Researcher packet: `/Users/ufukkeskin/Project/RESEARCHER-PACKET-R1.md`
  2) Handoff gaps: `/Users/ufukkeskin/Project/REVIEW-HANDOFF-T3-T4.md`
  3) Manuscript: `/Users/ufukkeskin/Project/Work-In-Progress/QCPwQMDPs.tex`
- Access policy: read-only; no file edits
- Output limit: <= 1500 tokens

## Your job
Independently verify each Researcher proposal. Do not accept derivations or novelty claims on trust.

## Required checks
For each proposal:
1. **Novelty supported by cited literature** (score 1–5)
2. **Improvement over current manuscript** (score 1–5)
3. **Mathematical consistency** (score 1–5)

Also verify:
- Assumptions explicitly stated and consistent
- Symbol definitions non-ambiguous
- Proof/derivation steps valid or clearly marked as sketches
- Edge cases/counterexamples where relevant
- Citation-to-claim alignment (title/authors/venue/year/DOI-URL support the exact claim)

## Acceptance rule
Accept a proposal only if **all three scores >= 4** and no correctness-critical issue remains.
If rejected, provide ranked defects and what must be fixed for a second round.

## Output format (strict)
A) Executive verdict (accept/reject per proposal)

B) Proposal-by-proposal table
- Proposal ID
- Novelty score (1–5) + evidence
- Improvement score (1–5) + evidence
- Math consistency score (1–5) + evidence
- Critical issues (if any)
- Decision: Accept / Reject

C) Citation audit notes
- Any missing/weak metadata
- Any claim-source mismatch
- Any preprint/journal-version concern

D) Accepted bundle for Writer (only accepted items)
- Exact claims allowed
- Required definitions to add
- Caveats/limitations that must be stated

E) Rework requests for Researcher (for rejected items)
- Ranked defects
- Minimal changes needed for Round 2

End with: `Token budget respected: yes/no`
