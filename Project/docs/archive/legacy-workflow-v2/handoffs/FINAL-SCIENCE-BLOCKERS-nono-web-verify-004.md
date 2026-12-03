# Final-Science Blockers to Resolve (from nono-web-verify-004)

All items below are mandatory closure targets for the next run. Each must be addressed with explicit manuscript edits and evidence.

1. The active effective-dimension section asserts a reduced net-size exponent without defining its parameter consistently or proving a sufficient reduced statistic and covering bound. R1P4 refutes only the specified reward-population shortcut; it neither establishes the manuscript’s reduction nor supplies a universal lower bound. See revised QCPwQMDPs.tex lines 1583–1603 and Local-Catechism-Def.tex lines 53–57.
2. The alpha-operator spread lemma has no proof, yet the continuity lemma and advertised epsilon-net guarantee depend on it. The net proof also equates a maximum absolute error with a signed difference and uses inconsistent indices. The exact signed-error counterexample in the checks disproves that equality. See revised QCPwQMDPs.tex lines 609–640 and 884–945.
3. The policy-optimality definitions do not establish the globally optimal selector subsequently used, and the certified Bellman-residual theorem invokes an undeclared terminal approximate function. These gaps remain in revised QCPwQMDPs.tex lines 507–557 and 741–809.
4. The rollout proof’s assertion that its inequality is strict if and only if immediate Bellman advantage is positive is false: strict continuation improvement can occur with zero immediate advantage. The theorem’s sufficient strictness implication does not justify that proof assertion. See revised QCPwQMDPs.tex lines 809–847.
5. The covering-number appendix scales an already epsilon-radius ball by epsilon in the denominator while deriving a single-epsilon exponent; its displayed derivation is invalid as written. See revised QCPwQMDPs.tex lines 1605–1654.
6. The unchanged abstract and introduction continue to advertise unsupported alpha-set cardinality analysis, practical applications, complete-state observability, and the unproved effective-dimension result. The active novelty positioning and cited-source fit were not independently verified; a limited or failed search cannot establish absence of prior work. See revised QCPwQMDPs.tex lines 169–209 and 596–604 and Local-Catechism-Def.tex lines 19–57.

## Required closure evidence in next run
- For each item: exact changed lines/sections in `Work-In-Progress/QCPwQMDPs.tex` or `Local-Catechism-Def.tex`.
- Proof-level justification or bounded counterexample checks where relevant.
- Final-science report must include an item-by-item closure table mapping blocker -> evidence.
