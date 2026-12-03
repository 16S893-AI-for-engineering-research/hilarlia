# Researcher Prompt (Round 2) — TASK-5 Rework

You are A-Researcher (Round 2).

## Context
- Prior round was evaluated and partially rejected.
- Evaluator accepted only P4 (assumptions/scope clarification).
- Rework needed for P1, P2, P3 based on ranked defects.

## Inputs
1) Evaluator output (latest) with ranked defects
2) Manuscript: `/Users/ufukkeskin/Project/Work-In-Progress/QCPwQMDPs.tex`
3) Prior handoff: `/Users/ufukkeskin/Project/REVIEW-HANDOFF-T3-T4.md`

## Constraints
- Read-only, no file edits.
- Output <= 3500 tokens including equations and citations.
- Separate facts from hypotheses.
- Peer-reviewed sources preferred; if preprint used, state status and why.

## Required rework targets

### P1 (highest priority): novelty demarcation
- Do **not** assert novelty without source-backed contrast.
- Either:
  A) Prove structural distinctness from prior qMDP formulations with a concrete differentiating construction, or
  B) Reframe as "first application/instantiation" explicitly.
- Provide one explicit worked contrast example showing what prior formalism cannot express directly (or why it can, if so).

### P2 (medium priority): worked example + algorithm
- Provide an explicit 2-qubit (or clearly justified 1-qubit) numeric example with:
  - concrete Kraus operators
  - reward observable
  - at least one hand-traced alpha-operator update
- Define all pseudocode symbols/indices precisely.
- Include operator-set growth bound as function of horizon and outcome cardinality.

### P3 (lowest priority, high-cost)
- Either provide a complete epsilon-approximation bound derivation with claim-to-source mapping,
  OR defer this proposal explicitly as future work pending proof.
- If retained, include exact complexity scaling assumptions and derivation steps.

## Output format (strict)
A) Executive delta from Round 1 (what changed)

B) Revised P1
- Claim (precise)
- Fact vs hypothesis tags
- Evidence/citations and claim-to-source mapping
- Differentiating example
- Manuscript insertion instructions

C) Revised P2
- Full concrete example (parameters/operators)
- One explicit alpha-operator computation step
- Defined pseudocode variables
- Complexity/cardinality bound
- Manuscript insertion instructions

D) Revised P3
- Either full proof-backed proposal with citations, or explicit deferment rationale

E) Citation block
- Title, authors, venue/year, DOI or stable URL, peer-reviewed/preprint status

F) Residual risks/questions for Evaluator
- Keep concise and testable

Quality bar:
- No unsupported novelty wording.
- No undefined symbols in algorithms.
- No approximation theorem without proof path or explicit deferment.