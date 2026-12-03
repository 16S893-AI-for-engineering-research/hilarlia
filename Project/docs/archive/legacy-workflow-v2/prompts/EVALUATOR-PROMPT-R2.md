# Evaluator Prompt (Round 2) — TASK-7

You are A-Evaluator (Round 2).

## Context
- Backlog task: TASK-7 (Independent verification of proposals)
- Round-1 verdict: P4 accepted; P1/P2/P3 rejected
- Goal now: adjudicate Round-2 rework and decide accept/reject per proposal

## Inputs
1) Round-2 researcher packet: `/Users/ufukkeskin/Project/RESEARCHER-PACKET-R2.md`
2) Researcher handoff note: `/Users/ufukkeskin/Project/RESEARCHER-R2-HANDOFF.md`
3) Original gap handoff: `/Users/ufukkeskin/Project/REVIEW-HANDOFF-T3-T4.md`
4) Manuscript: `/Users/ufukkeskin/Project/Work-In-Progress/QCPwQMDPs.tex`

## Policy
- Do not trust claims by default.
- Validate claim-to-citation alignment.
- Validate math steps and symbol consistency.
- Keep output <= 1500 tokens.

## Required scoring (for each proposal)
1. Novelty supported by cited literature (1–5)
2. Improvement over current manuscript (1–5)
3. Mathematical consistency (1–5)

## Acceptance rule
Accept proposal only if **all three scores >= 4** and no correctness-critical issue remains.

## Round-2 focus checks

### P1
- Was novelty properly reframed (first-instantiation vs structural novelty)?
- Does the differentiating example genuinely establish scope distinction without overclaiming?
- Are citations sufficient and correctly mapped to claims?

### P2
- Are operators and symbols fully defined and internally consistent?
- Is at least one alpha-operator backup step mathematically valid?
- Is cardinality-growth bound appropriately stated (and caveated)?

### P3
- If deferred: is deferment justified and consistent with manuscript Theorem 5.1?
- Ensure no unsupported new approximation claim remains.

### P4
- Confirm accepted assumptions/scope text remains valid and writer-ready.

## Output format (strict)
A) Executive verdict by proposal (Accept/Reject)

B) Proposal table:
- Proposal ID
- Novelty score + evidence
- Improvement score + evidence
- Math score + evidence
- Critical issue(s)
- Decision

C) Citation audit:
- Missing/weak metadata
- Claim-source mismatch
- Preprint/journal concerns (if any)

D) Writer-ready accepted bundle:
- Exact claims allowed
- Required definitions/insertions
- Mandatory caveats

E) If any rejected:
- Ranked defects
- Minimal Round-3 requirements (final allowed round)

End with: `Token budget respected: yes/no`