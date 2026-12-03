import PolicyLoss
import Lean.Util.CollectAxioms

/-!
The audit checks the reusable theorem and worked fixed-start certificate for
transitive dependencies on only Lean's standard foundations. In particular,
`PolicyLoss.sorryAx` and other custom axioms are not permitted.
-/
open Lean Elab Command in
elab "#audit_policy_loss" : command => do
  let allowed : Array Name := #[``propext, ``Classical.choice, ``Quot.sound]
  let declarations : Array Name := #[
    ``PolicyLoss.FiniteMDP.expectation_mono,
    ``PolicyLoss.FiniteMDP.expectation_const,
    ``PolicyLoss.FiniteMDP.expectation_abs_le,
    ``PolicyLoss.FiniteMDP.approximateGreedy_loss_bound,
    ``PolicyLoss.FiniteMDP.approximateGreedyCertificate,
    ``PolicyLoss.Examples.toy_error_nonnegative,
    ``PolicyLoss.Examples.toy_approximation_error,
    ``PolicyLoss.Examples.toy_policy_is_approx_greedy,
    ``PolicyLoss.Examples.toyCertificate,
    ``PolicyLoss.Examples.toy_certificate_bound,
    ``PolicyLoss.Examples.toy_actual_fixed_start_loss,
    ``PolicyLoss.Examples.toy_bound_beats_horizon_reward_range,
    ``PolicyLoss.Quantum.krausMap_completelyPositive,
    ``PolicyLoss.Quantum.outcomeMap_completelyPositive,
    ``PolicyLoss.Quantum.outcomeProbability_sum_one,
    ``PolicyLoss.Quantum.quantum_action_value,
    ``PolicyLoss.Quantum.successorDensity_zero_probability,
    ``PolicyLoss.Quantum.quantum_approximate_greedy_certificate]
  for name in declarations do
    let axioms ← Lean.collectAxioms name
    for ax in axioms do
      unless allowed.contains ax do
        throwError "POLICY-LOSS AUDIT FAILED: {name} depends on {ax}"
    logInfo m!"PASS {name}: {axioms}"
  logInfo "POLICY-LOSS AUDIT PASSED: all listed declarations use only standard Lean axioms."

#audit_policy_loss
#check PolicyLoss.Examples.toyCertificate
#check PolicyLoss.FiniteMDP.approximateGreedy_loss_bound
