import Mathlib.Data.Real.Basic
import Mathlib.Data.Finset.Max
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Finite-horizon MDPs and fixed-start policy-loss certificates

The state space is arbitrary; only the action and outcome sets are finite.  This
is intentional: a quantum instance has an uncountable density-operator state
space but finitely many actions and instrument outcomes.  The horizon argument
is the number of decisions remaining, which keeps the Bellman recursion
structurally recursive.
-/

noncomputable section

namespace PolicyLoss

/-- A finite-outcome, finite-action, finite-horizon (time-inhomogeneous) MDP.

`outcomeProb t s a y` is the probability of outcome `y`; `nextState` gives the
conditional successor state.  Its value at zero-probability outcomes is
irrelevant because that branch is multiplied by zero. -/
structure FiniteMDP (State Action Outcome : Type)
    [Fintype Action] [DecidableEq Action] [Nonempty Action]
    [Fintype Outcome] [DecidableEq Outcome] where
  reward : Nat → State → Action → ℝ
  outcomeProb : Nat → State → Action → Outcome → ℝ
  nextState : Nat → State → Action → Outcome → State
  outcomeProb_nonneg : ∀ t s a y, 0 ≤ outcomeProb t s a y
  outcomeProb_sum_one : ∀ t s a, (∑ y : Outcome, outcomeProb t s a y) = 1

namespace FiniteMDP

variable {State Action Outcome : Type}
  [Fintype Action] [DecidableEq Action] [Nonempty Action]
  [Fintype Outcome] [DecidableEq Outcome]

/-- The expectation of a continuation value over finite outcomes. -/
def expectation (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (f : State → ℝ) : ℝ :=
  ∑ y : Outcome, M.outcomeProb t s a y * f (M.nextState t s a y)

theorem expectation_mono (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) {f g : State → ℝ}
    (h : ∀ s', f s' ≤ g s') :
    M.expectation t s a f ≤ M.expectation t s a g := by
  unfold expectation
  apply Finset.sum_le_sum
  intro y hy
  exact mul_le_mul_of_nonneg_left (h _) (M.outcomeProb_nonneg t s a y)

theorem expectation_const (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (c : ℝ) :
    M.expectation t s a (fun _ => c) = c := by
  unfold expectation
  calc
    (∑ y : Outcome, M.outcomeProb t s a y * c)
        = (∑ y : Outcome, M.outcomeProb t s a y) * c := by rw [Finset.sum_mul]
    _ = c := by rw [M.outcomeProb_sum_one]; ring

theorem expectation_sub (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (f g : State → ℝ) :
    M.expectation t s a f - M.expectation t s a g =
      M.expectation t s a (fun s' => f s' - g s') := by
  unfold expectation
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro y hy
  ring

theorem expectation_abs_le (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (f : State → ℝ) (ε : ℝ)
    (h : ∀ s', |f s'| ≤ ε) :
    |M.expectation t s a f| ≤ ε := by
  have hUpper : M.expectation t s a f ≤ ε := by
    calc
      M.expectation t s a f ≤ M.expectation t s a (fun _ => ε) :=
        M.expectation_mono t s a (fun s' => (abs_le.mp (h s')).2)
      _ = ε := M.expectation_const t s a ε
  have hLower : -ε ≤ M.expectation t s a f := by
    calc
      -ε = M.expectation t s a (fun _ => -ε) := by
        rw [M.expectation_const]
      _ ≤ M.expectation t s a f :=
        M.expectation_mono t s a (fun s' => (abs_le.mp (h s')).1)
  exact abs_le.mpr ⟨hLower, hUpper⟩

/-- State-action value of taking `a` now and then using `future`. -/
def actionValue (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (future : State → ℝ) : ℝ :=
  M.reward t s a + M.expectation t s a future

theorem actionValue_sub (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (V W : State → ℝ) :
    M.actionValue t s a V - M.actionValue t s a W =
      M.expectation t s a (fun s' => V s' - W s') := by
  unfold actionValue
  calc
    (M.reward t s a + M.expectation t s a V) -
        (M.reward t s a + M.expectation t s a W)
        = M.expectation t s a V - M.expectation t s a W := by ring
    _ = M.expectation t s a (fun s' => V s' - W s') :=
      M.expectation_sub t s a V W

theorem actionValue_abs_error (M : FiniteMDP State Action Outcome) (t : Nat)
    (s : State) (a : Action) (V W : State → ℝ) (ε : ℝ)
    (h : ∀ s', |V s' - W s'| ≤ ε) :
    |M.actionValue t s a V - M.actionValue t s a W| ≤ ε := by
  rw [M.actionValue_sub]
  exact M.expectation_abs_le t s a (fun s' => V s' - W s') ε h

/-- Bellman backup: choose the best current action. -/
def bellman (M : FiniteMDP State Action Outcome) (t : Nat)
    (future : State → ℝ) (s : State) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty (fun a => M.actionValue t s a future)

theorem actionValue_le_bellman (M : FiniteMDP State Action Outcome) (t : Nat)
    (future : State → ℝ) (s : State) (a : Action) :
    M.actionValue t s a future ≤ M.bellman t future s := by
  unfold bellman
  have hle := Finset.le_sup' (s := (Finset.univ : Finset Action))
    (f := fun a : Action => M.actionValue t s a future) (Finset.mem_univ a)
  simpa using hle

theorem exists_action_eq_bellman (M : FiniteMDP State Action Outcome) (t : Nat)
    (future : State → ℝ) (s : State) :
    ∃ a, M.actionValue t s a future = M.bellman t future s := by
  unfold bellman
  obtain ⟨a, ha, hEq⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty
    (fun a : Action => M.actionValue t s a future)
  exact ⟨a, hEq.symm⟩

/-- Bellman-optimal value for `n` decisions remaining. -/
def optimalValue (M : FiniteMDP State Action Outcome) : Nat → State → ℝ
  | 0, _ => 0
  | n + 1, s => M.bellman n (optimalValue M n) s

/-- A deterministic Markov policy, indexed by the number of decisions remaining. -/
abbrev Policy (State Action : Type) := Nat → State → Action

def policyValue (M : FiniteMDP State Action Outcome)
    (π : Policy State Action) : Nat → State → ℝ
  | 0, _ => 0
  | n + 1, s => M.actionValue n s (π n s) (policyValue M π n)

@[simp] theorem optimalValue_zero (M : FiniteMDP State Action Outcome) (s : State) :
    optimalValue M 0 s = 0 := rfl

@[simp] theorem optimalValue_succ (M : FiniteMDP State Action Outcome) (n : Nat)
    (s : State) :
    optimalValue M (n + 1) s = M.bellman n (optimalValue M n) s := rfl

@[simp] theorem policyValue_zero (M : FiniteMDP State Action Outcome)
    (π : Policy State Action) (s : State) : policyValue M π 0 s = 0 := rfl

@[simp] theorem policyValue_succ (M : FiniteMDP State Action Outcome)
    (π : Policy State Action) (n : Nat) (s : State) :
    policyValue M π (n + 1) s = M.actionValue n s (π n s) (policyValue M π n) := rfl

/-- The fixed-start loss is a scalar at one named initial state, not a supremum
or maximum over the state space. -/
def fixedStartLoss (M : FiniteMDP State Action Outcome) (π : Policy State Action)
    (horizon : Nat) (initial : State) : ℝ :=
  optimalValue M horizon initial - policyValue M π horizon initial

/-- A declared policy class is a predicate on deterministic Markov policies. -/
abbrev PolicyClass (State Action : Type) := Policy State Action → Prop

/-- A machine-checkable certificate for one constructed member of a policy class. -/
structure ClassBoundCertificate (M : FiniteMDP State Action Outcome)
    (C : PolicyClass State Action) (horizon : Nat) (initial : State) where
  candidate : Policy State Action
  candidate_mem : C candidate
  bound : ℝ
  bound_nonneg : 0 ≤ bound
  proves_bound : M.fixedStartLoss candidate horizon initial ≤ bound

/-- Candidate policies that are greedy with respect to an approximate value
family. -/
def ApproxGreedy (M : FiniteMDP State Action Outcome) (approx : Nat → State → ℝ)
    (π : Policy State Action) (horizon : Nat) : Prop :=
  ∀ n, n < horizon → ∀ s a,
    M.actionValue n s a (approx n) ≤ M.actionValue n s (π n s) (approx n)

/-- The declared policy class associated with an approximate value family. -/
def ApproxGreedyClass (M : FiniteMDP State Action Outcome)
    (approx : Nat → State → ℝ) (horizon : Nat) : PolicyClass State Action :=
  fun π => M.ApproxGreedy approx π horizon

/-- A cumulative certificate budget.  Each greedy decision contributes twice
the error in its continuation-value approximation. -/
def lossBudget (δ : Nat → ℝ) : Nat → ℝ
  | 0 => 0
  | n + 1 => lossBudget δ n + 2 * δ n

theorem lossBudget_eq_sum (δ : Nat → ℝ) (n : Nat) :
    lossBudget δ n = 2 * ∑ i ∈ Finset.range n, δ i := by
  induction n with
  | zero => simp [lossBudget]
  | succ n ih =>
      simp [lossBudget, ih, Finset.sum_range_succ, mul_add]

theorem lossBudget_nonneg (δ : Nat → ℝ) (hδ : ∀ n, 0 ≤ δ n) :
    ∀ n, 0 ≤ lossBudget δ n := by
  intro n
  induction n with
  | zero => simp [lossBudget]
  | succ n ih =>
      simp [lossBudget]
      exact add_nonneg ih (mul_nonneg (by norm_num) (hδ n))

/-- A greedy policy loses at most twice the accumulated uniform value-approximation
error over the decisions in a fixed horizon.  The conclusion is pointwise and can
be specialized to a chosen initial state; tightness is not asserted. -/
theorem approximateGreedy_loss_bound
    (M : FiniteMDP State Action Outcome) (π : Policy State Action)
    (approx : Nat → State → ℝ) (err : Nat → ℝ) :
    ∀ horizon,
      (∀ n, 0 ≤ err n) →
      (∀ n, n < horizon → ∀ s, |approx n s - optimalValue M n s| ≤ err n) →
      (∀ n, n < horizon → ∀ s a, M.actionValue n s a (approx n) ≤
        M.actionValue n s (π n s) (approx n)) →
      ∀ s, M.fixedStartLoss π horizon s ≤ lossBudget err horizon := by
  intro horizon
  induction horizon with
  | zero =>
      intro hErrNonneg hApprox hGreedy s
      simp [fixedStartLoss, optimalValue, policyValue, lossBudget]
  | succ n ih =>
      intro hErrNonneg hApprox hGreedy s
      have hApproxPrev : ∀ k, k < n → ∀ x,
          |approx k x - optimalValue M k x| ≤ err k := by
        intro k hk x
        exact hApprox k (Nat.lt_succ_of_lt hk) x
      have hGreedyPrev : ∀ k, k < n → ∀ x a,
          M.actionValue k x a (approx k) ≤ M.actionValue k x (π k x) (approx k) := by
        intro k hk x a
        exact hGreedy k (Nat.lt_succ_of_lt hk) x a
      have ihAll : ∀ x, M.fixedStartLoss π n x ≤ lossBudget err n :=
        ih hErrNonneg hApproxPrev hGreedyPrev
      have hApproxNow : ∀ x, |approx n x - optimalValue M n x| ≤ err n :=
        fun x => hApprox n (Nat.lt_succ_self n) x
      have hGreedyNow : ∀ x a,
          M.actionValue n x a (approx n) ≤ M.actionValue n x (π n x) (approx n) := by
        intro x a
        exact hGreedy n (Nat.lt_succ_self n) x a
      let aStar := Classical.choose (M.exists_action_eq_bellman n (optimalValue M n) s)
      have hStar : M.bellman n (optimalValue M n) s =
          M.actionValue n s aStar (optimalValue M n) := by
        have h := Classical.choose_spec (M.exists_action_eq_bellman n (optimalValue M n) s)
        simpa [aStar] using h.symm
      have hApproxStar : |M.actionValue n s aStar (optimalValue M n) -
          M.actionValue n s aStar (approx n)| ≤ err n :=
        M.actionValue_abs_error n s aStar (optimalValue M n) (approx n) (err n)
          (fun x => by simpa [abs_sub_comm] using hApproxNow x)
      have hApproxPolicy : |M.actionValue n s (π n s) (optimalValue M n) -
          M.actionValue n s (π n s) (approx n)| ≤ err n :=
        M.actionValue_abs_error n s (π n s) (optimalValue M n) (approx n) (err n)
          (fun x => by simpa [abs_sub_comm] using hApproxNow x)
      have hQGap :
          M.actionValue n s aStar (optimalValue M n) -
            M.actionValue n s (π n s) (optimalValue M n) ≤ 2 * err n := by
        have hGreedyHere := hGreedyNow s aStar
        have hStarUpper := (abs_le.mp hApproxStar).2
        have hPolicyLower := (abs_le.mp hApproxPolicy).1
        linarith
      have hFuture :
          M.expectation n s (π n s)
            (fun x => optimalValue M n x - policyValue M π n x) ≤ lossBudget err n := by
        calc
          M.expectation n s (π n s)
              (fun x => optimalValue M n x - policyValue M π n x)
              ≤ M.expectation n s (π n s) (fun _ => lossBudget err n) :=
                M.expectation_mono n s (π n s) (fun x => ihAll x)
          _ = lossBudget err n := M.expectation_const n s (π n s) (lossBudget err n)
      have hPolicyDiff :
          M.actionValue n s (π n s) (optimalValue M n) -
            M.actionValue n s (π n s) (policyValue M π n) =
              M.expectation n s (π n s)
                (fun x => optimalValue M n x - policyValue M π n x) :=
        M.actionValue_sub n s (π n s) (optimalValue M n) (policyValue M π n)
      unfold fixedStartLoss
      rw [optimalValue_succ, policyValue_succ, hStar]
      calc
        M.actionValue n s aStar (optimalValue M n) -
            M.actionValue n s (π n s) (policyValue M π n)
            = (M.actionValue n s aStar (optimalValue M n) -
                M.actionValue n s (π n s) (optimalValue M n)) +
              (M.actionValue n s (π n s) (optimalValue M n) -
                M.actionValue n s (π n s) (policyValue M π n)) := by ring
        _ ≤ 2 * err n + lossBudget err n := add_le_add hQGap (by rw [hPolicyDiff]; exact hFuture)
        _ = lossBudget err (n + 1) := by simp [lossBudget, add_comm]

/-- A fixed-start certificate for the approximate-greedy policy class. -/
def approximateGreedyCertificate
    (M : FiniteMDP State Action Outcome) (π : Policy State Action)
    (approx : Nat → State → ℝ) (err : Nat → ℝ)
    (horizon : Nat) (initial : State)
    (hErrNonneg : ∀ n, 0 ≤ err n)
    (hApprox : ∀ n, n < horizon → ∀ s, |approx n s - optimalValue M n s| ≤ err n)
    (hGreedy : ∀ n, n < horizon → ∀ s a, M.actionValue n s a (approx n) ≤
      M.actionValue n s (π n s) (approx n)) :
    ClassBoundCertificate M (M.ApproxGreedyClass approx horizon) horizon initial := by
  have hMem : M.ApproxGreedyClass approx horizon π := hGreedy
  have hBudgetNonneg : 0 ≤ lossBudget err horizon :=
    lossBudget_nonneg err hErrNonneg horizon
  exact ⟨π, hMem, lossBudget err horizon, hBudgetNonneg,
    approximateGreedy_loss_bound M π approx err horizon hErrNonneg hApprox hGreedy initial⟩

end FiniteMDP

end PolicyLoss
