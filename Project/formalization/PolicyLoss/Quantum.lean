import PolicyLoss.MDP
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Complex.BigOperators
import Mathlib.Data.Matrix.ConjTranspose
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

set_option maxRecDepth 4000
set_option maxHeartbeats 2000000
noncomputable section
open Matrix Complex
open scoped Matrix ComplexOrder

namespace PolicyLoss.Quantum

/-- Complex square matrices on a finite-dimensional Hilbert-space basis. -/
abbrev CMat (d : Nat) := Matrix (Fin d) (Fin d) ℂ

/-- Positive semidefiniteness stated directly with the real quadratic form. -/
def Positive {ι : Type*} [Fintype ι] [DecidableEq ι] (ρ : Matrix ι ι ℂ) : Prop :=
  ρᴴ = ρ ∧ ∀ x : ι → ℂ, 0 ≤ (dotProduct (star x) (ρ *ᵥ x)).re

/-- Density operators are Hermitian positive-semidefinite matrices of trace one. -/
def Density (d : Nat) := {ρ : CMat d // Positive ρ ∧ Matrix.trace ρ = 1}

theorem positive_of_posSemidef {d : Nat} (ρ : CMat d) (hρ : ρ.PosSemidef) :
    Positive ρ :=
  ⟨hρ.1, fun x => hρ.re_dotProduct_nonneg x⟩

theorem density_diag_nonneg {d : Nat} (ρ : Density d) (i : Fin d) :
    0 ≤ (ρ.1 i i).re := by
  have h := ρ.2.1.2 (Pi.single i 1)
  simpa [dotProduct, Matrix.mulVec, Pi.single_apply] using h

theorem positive_add {ι : Type*} [Fintype ι] [DecidableEq ι]
    (ρ σ : Matrix ι ι ℂ) (hρ : Positive ρ) (hσ : Positive σ) :
    Positive (ρ + σ) := by
  constructor
  · simp [Matrix.conjTranspose_add, hρ.1, hσ.1]
  · intro x
    simpa [Matrix.add_mulVec, dotProduct_add] using add_nonneg (hρ.2 x) (hσ.2 x)

theorem positive_real_smul {ι : Type*} [Fintype ι] [DecidableEq ι]
    (ρ : Matrix ι ι ℂ) (hρ : Positive ρ) (c : ℝ) (hc : 0 ≤ c) :
    Positive ((c : ℂ) • ρ) := by
  constructor
  · simp [Matrix.conjTranspose_smul, hρ.1]
  · intro x
    simp only [Matrix.smul_mulVec_assoc, dotProduct_smul]
    simpa using mul_nonneg hc (hρ.2 x)

theorem positive_kraus_term {ι : Type*} [Fintype ι] [DecidableEq ι]
    (ρ : Matrix ι ι ℂ) (hρ : Positive ρ) (K : Matrix ι ι ℂ) :
    Positive (K * ρ * Kᴴ) := by
  constructor
  · simp [Matrix.conjTranspose_mul, Matrix.mul_assoc, hρ.1]
  · intro x
    have h := hρ.2 (Kᴴ *ᵥ x)
    simpa only [star_mulVec, dotProduct_mulVec, vecMul_vecMul,
      Matrix.conjTranspose_conjTranspose] using h

theorem positive_sum_finset {ι κ : Type*} [Fintype κ] [DecidableEq κ]
    (s : Finset ι) (f : ι → Matrix κ κ ℂ) (hf : ∀ i ∈ s, Positive (f i)) :
    Positive (∑ i ∈ s, f i) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
      constructor <;> simp
  | @insert i s hi ih =>
      rw [Finset.sum_insert hi]
      exact positive_add _ _ (hf i (Finset.mem_insert_self i s))
        (ih (fun j hj => hf j (Finset.mem_insert_of_mem hj)))

/-- A finite Kraus family induces an operator-sum completely-positive map. -/
def krausMap {d r : Nat} (K : Fin r → CMat d) (ρ : CMat d) : CMat d :=
  ∑ k : Fin r, K k * ρ * (K k)ᴴ

theorem krausMap_positive {d r : Nat} (K : Fin r → CMat d)
    (ρ : CMat d) (hρ : Positive ρ) : Positive (krausMap K ρ) := by
  unfold krausMap
  apply positive_sum_finset Finset.univ
  intro k hk
  exact positive_kraus_term ρ hρ (K k)

/-- The action of a Kraus operator on an arbitrary finite ancilla is
`I ⊗ K`, written entrywise to keep the index convention explicit. -/
def liftKraus {d : Nat} (Ancilla : Type) [DecidableEq Ancilla]
    (K : CMat d) : Matrix (Ancilla × Fin d) (Ancilla × Fin d) ℂ :=
  fun i j => if i.1 = j.1 then K i.2 j.2 else 0

def liftedKrausMap {d r : Nat} (Ancilla : Type) [Fintype Ancilla]
    [DecidableEq Ancilla] (K : Fin r → CMat d)
    (ρ : Matrix (Ancilla × Fin d) (Ancilla × Fin d) ℂ) :=
  ∑ k : Fin r, liftKraus Ancilla (K k) * ρ * (liftKraus Ancilla (K k))ᴴ

/-- Complete positivity requires positivity of every finite-ancilla extension. -/
def IsCompletelyPositive {d r : Nat} (K : Fin r → CMat d) : Prop :=
  ∀ (Ancilla : Type) [Fintype Ancilla] [DecidableEq Ancilla]
    (ρ : Matrix (Ancilla × Fin d) (Ancilla × Fin d) ℂ),
    Positive ρ → Positive (liftedKrausMap Ancilla K ρ)

theorem krausMap_completelyPositive {d r : Nat} (K : Fin r → CMat d) :
    IsCompletelyPositive K := by
  intro Ancilla instFinite instDecidable ρ hρ
  unfold liftedKrausMap
  apply positive_sum_finset Finset.univ
  intro k hk
  exact positive_kraus_term ρ hρ (liftKraus Ancilla (K k))

/-- A finite-outcome quantum instrument, represented by Kraus operators. The
operator completeness equation is the total-instrument condition. Each outcome
map is completely positive by the finite-ancilla Kraus proof above. -/
structure KrausInstrument (d A Y R : Nat) where
  kraus : Nat → Fin A → Fin Y → Fin R → CMat d
  complete : ∀ t (a : Fin A),
    (∑ y : Fin Y, ∑ r : Fin R,
      (kraus t a y r)ᴴ * kraus t a y r) = 1
  rewardObservable : Nat → CMat d
  rewardPositive : ∀ t, Positive (rewardObservable t)

def outcomeMap {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (t : Nat) (a : Fin A) (y : Fin Y) (ρ : CMat d) : CMat d :=
  krausMap (I.kraus t a y) ρ

theorem outcomeMap_positive {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (t : Nat) (a : Fin A) (y : Fin Y) (ρ : CMat d) (hρ : Positive ρ) :
    Positive (outcomeMap I t a y ρ) :=
  krausMap_positive (I.kraus t a y) ρ hρ

theorem outcomeMap_completelyPositive {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (t : Nat) (a : Fin A) (y : Fin Y) :
    IsCompletelyPositive (I.kraus t a y) :=
  krausMap_completelyPositive (I.kraus t a y)

theorem trace_eq_real_coe {d : Nat} (A : CMat d) (hA : Aᴴ = A) :
    Matrix.trace A = ((Matrix.trace A).re : ℂ) := by
  have hstar : star (Matrix.trace A) = Matrix.trace A := by
    rw [← Matrix.trace_conjTranspose, hA]
  exact (Complex.conj_eq_iff_re.mp hstar).symm

theorem trace_re_nonneg {d : Nat} (A : CMat d) (hA : Positive A) :
    0 ≤ (Matrix.trace A).re := by
  unfold Matrix.trace
  rw [Complex.re_sum]
  apply Finset.sum_nonneg
  intro i hi
  have h := hA.2 (Pi.single i 1)
  simpa [dotProduct, Matrix.mulVec, Pi.single_apply] using h

def outcomeProbability {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (t : Nat) (ρ : Density d) (a : Fin A) (y : Fin Y) : ℝ :=
  (Matrix.trace (outcomeMap I t a y ρ.1)).re

theorem outcomeProbability_nonneg {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (t : Nat) (ρ : Density d)
    (a : Fin A) (y : Fin Y) : 0 ≤ outcomeProbability I t ρ a y := by
  unfold outcomeProbability
  exact trace_re_nonneg _ (outcomeMap_positive I t a y ρ.1 ρ.2.1)

theorem outcome_trace_real {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (t : Nat) (ρ : Density d)
    (a : Fin A) (y : Fin Y) :
    Matrix.trace (outcomeMap I t a y ρ.1) =
      ((outcomeProbability I t ρ a y : ℝ) : ℂ) := by
  exact trace_eq_real_coe _ (outcomeMap_positive I t a y ρ.1 ρ.2.1).1

theorem outcomeProbability_sum_one {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (t : Nat) (ρ : Density d) (a : Fin A) :
    (∑ y : Fin Y, outcomeProbability I t ρ a y) = 1 := by
  have htrace : Matrix.trace (∑ y : Fin Y, outcomeMap I t a y ρ.1) = Matrix.trace ρ.1 := by
    calc
      Matrix.trace (∑ y : Fin Y, outcomeMap I t a y ρ.1)
          = ∑ y : Fin Y, ∑ r : Fin R,
              Matrix.trace (I.kraus t a y r * ρ.1 * (I.kraus t a y r)ᴴ) := by
              simp [outcomeMap, krausMap, Matrix.trace_sum]
      _ = ∑ y : Fin Y, ∑ r : Fin R,
              Matrix.trace ((I.kraus t a y r)ᴴ * I.kraus t a y r * ρ.1) := by
              apply Finset.sum_congr rfl
              intro y hy
              apply Finset.sum_congr rfl
              intro r hr
              exact Matrix.trace_mul_cycle (I.kraus t a y r) ρ.1 (I.kraus t a y r)ᴴ
      _ = Matrix.trace ((∑ y : Fin Y, ∑ r : Fin R,
              (I.kraus t a y r)ᴴ * I.kraus t a y r) * ρ.1) := by
              simp_rw [← Matrix.trace_sum, ← Matrix.sum_mul]
      _ = Matrix.trace ρ.1 := by rw [I.complete t a]; simp
  have hreal : (Matrix.trace (∑ y : Fin Y, outcomeMap I t a y ρ.1)).re = 1 := by
    rw [htrace, ρ.2.2]
    norm_num
  calc
    (∑ y : Fin Y, outcomeProbability I t ρ a y)
        = (∑ y : Fin Y, Matrix.trace (outcomeMap I t a y ρ.1)).re := by
            simp [outcomeProbability, Complex.re_sum]
    _ = (Matrix.trace (∑ y : Fin Y, outcomeMap I t a y ρ.1)).re := by
            rw [Matrix.trace_sum, Complex.re_sum]
    _ = 1 := hreal

/-- The normalized successor state. For a zero-probability outcome it returns
`fallback`; the unreachable branch therefore never divides by zero. -/
def successorDensity {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (fallback : Density d) (t : Nat) (ρ : Density d) (a : Fin A) (y : Fin Y) :
    Density d := by
  let σ := outcomeMap I t a y ρ.1
  let p := outcomeProbability I t ρ a y
  by_cases hp : 0 < p
  · have hpne : p ≠ 0 := ne_of_gt hp
    refine ⟨((p⁻¹ : ℝ) : ℂ) • σ, ?_⟩
    constructor
    · exact positive_real_smul σ (outcomeMap_positive I t a y ρ.1 ρ.2.1)
        (p⁻¹) (inv_nonneg.mpr hp.le)
    · have hprob : Matrix.trace σ = ((p : ℝ) : ℂ) := by
        dsimp [σ, p]
        exact outcome_trace_real I t ρ a y
      calc
        Matrix.trace (((p⁻¹ : ℝ) : ℂ) • σ)
            = ((p⁻¹ : ℝ) : ℂ) * Matrix.trace σ := by simp [Matrix.trace_smul]
        _ = 1 := by rw [hprob]; exact_mod_cast (inv_mul_cancel₀ hpne)
  · exact fallback

def quantumReward {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (t : Nat) (ρ : Density d) (a : Fin A) : ℝ :=
  ∑ y : Fin Y, (Matrix.trace (I.rewardObservable t * outcomeMap I t a y ρ.1)).re

/-- The Kraus instrument induces a finite-outcome MDP over density operators.
The initial density is also the safe successor representative for null outcomes. -/
def toFiniteMDP {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (fallback : Density d) [NeZero A] :
    PolicyLoss.FiniteMDP (Density d) (Fin A) (Fin Y) where
  reward := quantumReward I
  outcomeProb := outcomeProbability I
  nextState := successorDensity I fallback
  outcomeProb_nonneg := by
    intro t ρ a y
    exact outcomeProbability_nonneg I t ρ a y
  outcomeProb_sum_one := by
    intro t ρ a
    exact outcomeProbability_sum_one I t ρ a

@[simp] theorem toFiniteMDP_reward {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (fallback : Density d) [NeZero A] (t : Nat) (ρ : Density d) (a : Fin A) :
    (toFiniteMDP I fallback).reward t ρ a = quantumReward I t ρ a := rfl

/-- The abstract MDP action value unfolds to the quantum reward plus the
outcome-probability-weighted value of normalized successor densities. -/
@[simp] theorem quantum_action_value {d A Y R : Nat} (I : KrausInstrument d A Y R)
    (fallback : Density d) [NeZero A] (t : Nat) (ρ : Density d) (a : Fin A)
    (V : Density d → ℝ) :
    (toFiniteMDP I fallback).actionValue t ρ a V =
      quantumReward I t ρ a +
        ∑ y : Fin Y, outcomeProbability I t ρ a y *
          V (successorDensity I fallback t ρ a y) := rfl

theorem successorDensity_zero_probability {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (fallback ρ : Density d)
    (t : Nat) (a : Fin A) (y : Fin Y)
    (hp : outcomeProbability I t ρ a y = 0) :
    successorDensity I fallback t ρ a y = fallback := by
  unfold successorDensity
  simp [hp]

/-- The generic fixed-start certificate specializes to finite-dimensional
quantum instruments without changing its assumptions or conclusion. -/
def quantum_approximate_greedy_certificate {d A Y R : Nat}
    (I : KrausInstrument d A Y R) (fallback initial : Density d) [NeZero A]
    (π : PolicyLoss.FiniteMDP.Policy (Density d) (Fin A)) (approx : Nat → Density d → ℝ)
    (err : Nat → ℝ) (horizon : Nat)
    (hErrNonneg : ∀ n, 0 ≤ err n)
    (hApprox : ∀ n, n < horizon → ∀ ρ,
      |approx n ρ - (toFiniteMDP I fallback).optimalValue n ρ| ≤ err n)
    (hGreedy : ∀ n, n < horizon → ∀ ρ a,
      (toFiniteMDP I fallback).actionValue n ρ a (approx n) ≤
        (toFiniteMDP I fallback).actionValue n ρ (π n ρ) (approx n)) :
    PolicyLoss.FiniteMDP.ClassBoundCertificate (toFiniteMDP I fallback)
      ((toFiniteMDP I fallback).ApproxGreedyClass approx horizon)
      horizon initial :=
  PolicyLoss.FiniteMDP.approximateGreedyCertificate (toFiniteMDP I fallback) π approx err
    horizon initial hErrNonneg hApprox hGreedy

end PolicyLoss.Quantum
