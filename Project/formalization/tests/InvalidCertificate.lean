import PolicyLoss

/-- Deliberately false: the negative certificate test must fail to compile. -/
theorem invalid_fixed_start_certificate :
    PolicyLoss.FiniteMDP.fixedStartLoss
      PolicyLoss.Examples.toyMDP PolicyLoss.Examples.toyPolicy 2 false ≤ 0 := by
  norm_num [PolicyLoss.FiniteMDP.fixedStartLoss,
    PolicyLoss.Examples.toyPolicy, PolicyLoss.Examples.toyMDP,
    PolicyLoss.Examples.toyNext, PolicyLoss.FiniteMDP.optimalValue,
    PolicyLoss.FiniteMDP.policyValue, PolicyLoss.FiniteMDP.bellman,
    PolicyLoss.FiniteMDP.actionValue, PolicyLoss.FiniteMDP.expectation]
