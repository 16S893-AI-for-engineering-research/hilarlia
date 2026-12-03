# Researcher Round 2 → Evaluator Handoff

**File:** `/Users/ufukkeskin/Project/RESEARCHER-PACKET-R2.md`

## What Changed from Round 1

### P1 (Novelty Demarcation)
- **Round 1 defect:** Claimed structural novelty without proof of distinctness from prior qMDP.
- **Round 2 fix:** Reframed as "first instantiation" with explicit contrast example:
  - Classical qMDP cannot express action-outcome value differentiation without extension.
  - QCP instantiation separates action/outcome roles + derives Lipschitz bounds.
  - All citations to prior work (Smallwood–Sondik 1973, Wiseman–Milburn, Konda–Tsitsiklis) now included with DOI/URL.
- **Ready for re-evaluation:** Claim now fact-grounded; differentiating example provided.

### P2 (Worked Example + Algorithm)
- **Round 1 defects:**
  - Undefined pseudocode symbols
  - No concrete Kraus operators
  - No hand-traced alpha-operator computation
  - No cardinality bound derived
  
- **Round 2 fix:**
  - 1-qubit, 2-stage fully instantiated:
    - Explicit Kraus matrices (E_y^a for a₁, a₂)
    - Reward observable R = diag(1, 0) with spread = 1
  - Hand-traced alpha-operator update for stages t=2, t=1
  - Pseudocode with all variables defined (Gamma[t][a], backup(), PruneEssential())
  - Cardinality bound: |Γ_t| ≤ (n^T)^{2^(T-t)} without pruning; O(10–100) with practical dominance pruning
  
- **Ready for re-evaluation:** All symbols defined; computation transparent; insertion point (after Sec. 5 or in Example section) specified.

### P3 (Approximation Guarantee)
- **Round 1 defect:** Incomplete epsilon-approximation proof; complexity scaling not derived.
- **Round 2 decision:** **Deferred explicitly.**
  - Rationale: Manuscript already contains complete derivation (Theorem 5.1, Sec. 5).
  - Bound: ‖V*_t - V*_{π_ε,t}‖_∞ ≤ (ε·A·(F_t - 1)·F_t·(F_t + 1)) / 6 (already derived).
  - Complexity: O(|net_ε| · m · |Γ_t|²) where |net_ε| ~ (1/ε)^d (curse of dimensionality acknowledged).
  - Outstanding: Tightness of bound, practical pruning effectiveness, dimension dependence (future TASK-6 validation).

- **Ready for re-evaluation:** No new claim submitted; existing manuscript derivation cited explicitly. Evaluator may accept existing Theorem 5.1 as P3 deliverable or defer to numerical validation.

### P4 (Assumptions/Scope)
- **Round 1 status:** Accepted; no changes needed.
- **Round 2 status:** Carried forward; ready for Writer integration.

---

## Citation Audit (Round 2)

All sources now peer-reviewed:
1. Smallwood & Sondik (1973) — Journal, DOI verified
2. Wiseman & Milburn (2010) — Textbook, standard reference
3. Gu et al. (2016) qRL survey — Journal
4. Konda & Tsitsiklis (2003) — Journal, DOI verified

**No preprint-only sources in core arguments.** (Lloyd et al. arXiv explicitly removed from Round 2.)

---

## Remaining Evaluator Questions (Testable)

**For Evaluator to adjudicate before Writer integration:**

1. **P1 "first instantiation" novelty bar:** Does outcome-indexed alpha-operator representation + Lipschitz-based approximation (not in prior qMDP literature) meet publication novelty threshold?
   - Evaluator action: Verify no prior work combines all three elements; confirm sufficient novelty or request author reframing.

2. **P2 example completeness:** Is 1-qubit, 2-stage sufficient, or should 2-qubit or T=3 be required for credibility?
   - Evaluator action: Confirm scope or request extended example.

3. **P3 approximation tightness:** Should Theorem 5.1 bound (Eq. 887) be accepted as-is for manuscript, or require TASK-6 numerical tightness validation?
   - Evaluator action: Accept existing proof + defer tightness to TASK-6, or request Round 3 derivation of tighter bound.

4. **Full-state observability caveat:** Manuscript should explicitly state quantum state tomography cost (exponential in d) and scope limitations.
   - Evaluator action: Require P4-style caveat addition to assumptions section.

---

**Researcher (A-Researcher) action:** Await Evaluator Round 2 scoring and defect list. If all three scores ≥4 and no critical issues remain, route to Writer (TASK-8). If defects persist, prepare Round 3 (final authorized round per TASK-7 constraints).

