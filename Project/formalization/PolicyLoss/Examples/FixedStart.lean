import PolicyLoss.MDP
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

noncomputable section

namespace PolicyLoss.Examples

open PolicyLoss
open PolicyLoss.FiniteMDP

/-- The next state is action-selected only at the initial state with two
remaining decisions. This toy model makes the loss of a class-specific
approximate-value policy visible at one fixed initial state. -/
def toyNext (t : Nat) (s a : Bool) : Bool :=
  if t = 1 ∧ s = false then a else false

def toyMDP : FiniteMDP Bool Bool Unit where
  reward := fun t s _ => if t = 0 ∧ s = false then 1 else 0
  outcomeProb := fun _ _ _ _ => 1
  nextState := fun t s a _ => toyNext t s a
  outcomeProb_nonneg := by intro; norm_num
  outcomeProb_sum_one := by intro; simp

def toyPolicy : Policy Bool Bool := fun n s =>
  if n = 1 ∧ s = false then true else false

def toyApprox (n : Nat) (s : Bool) : ℝ :=
  if n = 1 then (if s = false then (2 : ℝ) / 5 else (3 : ℝ) / 5)
  else optimalValue toyMDP n s

def toyError (n : Nat) : ℝ := if n = 1 then (3 : ℝ) / 5 else 0

theorem toy_error_nonnegative : ∀ n, 0 ≤ toyError n := by
  intro n
  unfold toyError
  split <;> norm_num

theorem toy_approximation_error :
    ∀ n, n < 2 → ∀ s, |toyApprox n s - optimalValue toyMDP n s| ≤ toyError n := by
  intro n hn s
  cases n with
  | zero =>
      simp [toyApprox, toyError]
  | succ n =>
      cases n with
      | zero =>
          cases s with
          | false =>
              have hOpt : optimalValue toyMDP 1 false = 1 := by
                norm_num [optimalValue, toyMDP, toyNext, FiniteMDP.bellman,
                  FiniteMDP.actionValue, FiniteMDP.expectation]
              have hApprox : toyApprox 1 false = (2 : ℝ) / 5 := by
                norm_num [toyApprox]
              rw [hApprox, hOpt]
              apply abs_le.mpr
              constructor <;> norm_num [toyError]
          | true =>
              have hOpt : optimalValue toyMDP 1 true = 0 := by
                norm_num [optimalValue, toyMDP, toyNext, FiniteMDP.bellman,
                  FiniteMDP.actionValue, FiniteMDP.expectation]
              have hApprox : toyApprox 1 true = (3 : ℝ) / 5 := by
                norm_num [toyApprox]
              rw [hApprox, hOpt]
              apply abs_le.mpr
              constructor <;> norm_num [toyError]
      | succ n => omega

theorem toy_policy_is_approx_greedy :
    ∀ n, n < 2 → ∀ s a,
      toyMDP.actionValue n s a (toyApprox n) ≤
        toyMDP.actionValue n s (toyPolicy n s) (toyApprox n) := by
  intro n hn s a
  cases n with
  | zero =>
      cases s <;> cases a <;>
        norm_num [toyApprox, toyPolicy, toyMDP, toyNext,
          FiniteMDP.actionValue, FiniteMDP.expectation]
  | succ n =>
      cases n with
      | zero =>
          cases s <;> cases a <;>
            norm_num [toyApprox, toyPolicy, toyMDP, toyNext,
              FiniteMDP.actionValue, FiniteMDP.expectation]
      | succ n => omega

def toyCertificate :
    ClassBoundCertificate toyMDP (ApproxGreedyClass toyMDP toyApprox 2) 2 false :=
  approximateGreedyCertificate toyMDP toyPolicy toyApprox toyError 2 false
    toy_error_nonnegative toy_approximation_error toy_policy_is_approx_greedy

theorem toy_certificate_bound : toyCertificate.bound = (6 : ℝ) / 5 := by
  norm_num [toyCertificate, approximateGreedyCertificate, lossBudget, toyError]

theorem toy_actual_fixed_start_loss :
    toyMDP.fixedStartLoss toyPolicy 2 false = 1 := by
  norm_num [FiniteMDP.fixedStartLoss, toyPolicy, toyMDP, toyNext,
    FiniteMDP.optimalValue, FiniteMDP.policyValue, FiniteMDP.bellman,
    FiniteMDP.actionValue, FiniteMDP.expectation]

theorem toy_bound_beats_horizon_reward_range : toyCertificate.bound < 2 := by
  rw [toy_certificate_bound]
  norm_num

end PolicyLoss.Examples
