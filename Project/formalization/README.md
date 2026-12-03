# Fixed-start policy-loss certificates

This package is the first formalization layer for the policy-class verification
system. It is pinned to Lean 4.19.0 and Mathlib v4.19.0; `lake-manifest.json`
locks the transitive dependency revisions. It does not change the global `elan`
default.

## Claim being certified

`FiniteMDP` permits an arbitrary state type, with finite actions and finite
outcomes. The quantum adapter in `PolicyLoss.Quantum` represents states as
finite-dimensional density operators and each outcome-conditioned map by Kraus
operators. The operator-completeness proof yields normalized outcome
probabilities, and the finite-ancilla Kraus-lift theorem certifies complete
positivity. A zero-probability successor uses an explicit fallback density, so
no normalization divides by zero. Rewards and transition rows may vary with the
remaining horizon.

`optimalValue` and `policyValue` are defined by finite-horizon Bellman
recursion. `fixedStartLoss M pi H rho0` is exactly

```text
optimalValue M H rho0 - policyValue M pi H rho0
```

It is one scalar for the named initial state `rho0`; it is not a supremum over
all starts. `ClassBoundCertificate` pairs a policy, proof that it belongs to a
declared class, a nonnegative real bound, and a kernel-checked proof of that
fixed-start inequality.

The first reusable policy class consists of policies greedy with respect to an
approximate continuation-value family. If the class supplies a uniform value
error `err n` at each continuation horizon `n`, the theorem proves

```text
V*(H, rho0) - V^pi(H, rho0) <= 2 * sum_{n < H} err n.
```

The conclusion is evaluated only at `rho0`, though its current error premise is
uniform over states. The bound need not be tight. The worked `Bool`-state
example has actual loss `1`, a certified bound `6/5`, and a horizon reward-range
bound of `2`, so its certificate is parameter-dependent and informative rather
than the trivial range bound.

## Build and test

The initial dependency resolution/cache setup requires network access. For
repeatable verification, provision the exact revisions in `lake-manifest.json`
and the Mathlib cache once; the verification script itself does **not** run
`lake update`, install toolchains, or fetch packages. It fails if pinned
packages are absent.

```bash
cd formalization
lake build
lake env lean Audit.lean
python3 scripts/test_certificates.py
```

`Audit.lean` checks the transitive axioms of the generic loss theorem, worked
certificate, Kraus complete-positivity proof, quantum probability normalization,
and fixed-start quantum certificate, permitting only `propext`,
`Classical.choice`, and `Quot.sound`. The negative fixture contains a false
fixed-start claim and must fail to compile. Lean kernel verification establishes
the encoded theorem under its explicit assumptions; the Auditor must still check
that those assumptions and definitions faithfully represent the manuscript's
quantum model.

## Researcher handoff

A Researcher may optionally return up to two `lean_certificates`, each linked to
a research-idea ID and containing `id`, `idea_id`, `policy_class`,
`theorem_name`, `initial_state`, `bound`, `assumptions`, and `lean_source`. The
named declaration must have type `PolicyLoss.FiniteMDP.ClassBoundCertificate`.
The controller bounds source/metadata size, checks imports and forbidden proof
placeholders, then compiles the candidate and a generated axiom/type audit in a
Nono network-blocked scratch workspace. It invokes the pinned Lean binary
directly—never `lake update` or a dependency downloader—and reads only the
preprovisioned, Lake-locked `.olean` caches. Successful controller reports are
stored at `Agent-Outputs/Lean-Certificates/round-XX-verification.json` for the
Auditor. A failed source, missing declaration, unapproved axiom, wrong result
type, or resource-limit violation blocks the Researcher handoff. Lean success
is not a substitute for checking the relation between theorem assumptions,
metadata, and manuscript claim.
