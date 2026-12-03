# Researcher Packet (Round 1)

Source: user-provided TASK-5 researcher output.

## A) Executive summary (as provided)
1. Core contribution framed as finite-dimensional Hilbert-space reduction of quantum control to piecewise-linear value representation (alpha-operator analog of alpha-vectors).
2. Claimed differentiator: mixed-outcome feedback from separate action/task instruments beyond standard single-instrument qMDP framing.
3. Actionability gaps acknowledged: missing worked example, pseudocode, complexity scaling, approximation scheme.
4. Assumptions under-specified: reward structure, observability model, instrument-role clarity.
5. Proposed fixes: P1 novelty demarcation, P2 worked example + pseudocode, P3 approximation/complexity, P4 assumptions/scope.

## B) Prior-art map (as provided)
Researcher referenced:
- Smallwood & Sondik (1973) alpha-vectors (POMDP)
- Konda & Tsitsiklis (2003) actor-critic baseline
- Wiseman & Milburn (2014) quantum measurement/control
- qRL survey-style references (incl. Gu et al. mention)
- Puterman (MDP monograph)

Key claimed relationship:
- Form of value representation resembles classical alpha-vector methods;
- novelty is in operator-space + action/task instrument composition.

## C) Proposal set (as provided)

### P1 — Formal novelty demarcation
- Claim: QCP extends qMDP via separate action + task instruments with mixed-outcome pairing.
- Assumptions: finite-dimensional H, CPTNI instruments, outcome indexing, controller observability model.
- Math sketch: operator Bellman form and alpha-operator set; contrasts with discrete-state alpha-vectors.
- Manuscript additions requested: explicit contrast paragraph + comparison table.
- Risk noted: structural novelty only unless computational tractability added.

### P2 — Worked finite-dimensional example + exact algorithm
- Claim: 2-stage qubit toy instance solvable exactly with explicit alpha-operator computation.
- Includes pseudocode for backward construction of operator sets and policy extraction.
- Complexity note: operator-set explosion with horizon/outcomes.
- Manuscript additions: new example section, explicit Kraus operators, complexity subsection.

### P3 — Approximation guarantee via discretization
- Claim: epsilon-approximate policy via density-space net + Lipschitz continuity argument.
- Assumptions: bounded rewards, continuity/spread-based bound, net resolution delta tied to epsilon.
- Includes pseudocode and complexity expression (polynomial in d and 1/epsilon; still exponential in horizon/outcomes).
- Manuscript additions: approximation theorem section + exact-vs-approx complexity table.

### P4 — Explicit assumptions/scope section
- Claim: manuscript should explicitly state observability, reward measurement, instrument composition, Markov assumptions.
- Practical applicability limits and caveats listed.
- Manuscript additions: assumptions subsection + practical-interpretation table.

## D) Citation metadata block (as provided)
1. Smallwood & Sondik (1973), Operations Research, DOI: 10.1287/opre.21.5.1071
2. Wiseman & Milburn (2014), Quantum Measurement and Control (CUP)
3. Lloyd et al. arXiv:1307.0411 (researcher flagged journal mapping uncertainty)
4. Konda & Tsitsiklis (2003), SIAM JCO, DOI: 10.1137/S0363012901385812
5. Puterman (2005), MDP monograph

## E) Open evaluator questions (as provided)
- Distinctness/pruning of alpha-operators
- Realism/cost of full-state observability (tomography burden)
- Tightness of approximation bound
- Validity of instrument decoupling assumption
- Baseline comparison against classical POMDP solvers

---

## Note to Evaluator
This packet is a faithful, compact transfer of the Researcher round-1 content. Evaluate claim-to-citation support and mathematical consistency independently; do not accept novelty claims without source-aligned evidence.