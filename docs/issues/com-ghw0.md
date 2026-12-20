---
id: com-ghw0
status: open
deps: [com-uyag]
links: []
created: 2026-12-20T09:08:36Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Ground projections from the instance environment's root proofs at instantiation


## Contract

Per the contract defined in [com-uyag](com-uyag.md): one projection
substitution operation used by every instantiation-time consumer (body term
grounding and retained witness replay alike) closes `P#Trait.A` by reading
`A` from the root proof in the explicit instance environment, along a
retained trait path when the conformance is derived. No consumer selects a
conformance again at instantiation; a missing root fails, it is not
repaired by a query.

## Path

Producer: caller admission of the callee's clauses (call constraint plan ->
`CallableConstraintBindings`), provided-body proof, conditional witness
condition proofs. Saved fact: root proofs in `InstanceEnvironment`.
Consumers: `groundTermForBody` / `closeBodyProjectionTerms`,
`replaySelectedWitnessContext` / `finishRetainedWitness`, and every other row
com-uyag assigns here. Competing paths to remove: the `traitPatternProof`
fallback in `closeBodyProjectionTermsRecording` and any other
instantiation-time reselection com-uyag lists.

## Scenarios

- RED (com-lr5x, fixtures on branch wip/com-lr5x): `for` over
  `Array[G#Mk.Out]` with I64 and String outputs and over a user
  `Bag[G#Mk.Out]` (tests/fixtures/run/for_projection_element.pw); paramTotal
  and projectionTotal of existential_inherited_binding_projection_merge.
- Root along a trait path (projection of an associated type of a bound, for
  example `G#Iterable.Iter#Iterator.Item`).
- Provided-body proof and implementation-clause roots.
- View control: a caller whose root was selected through an extension view
  that shadows the bare implementation; the instance must read the view's
  output. Unverified whether today's body reselection gets this wrong;
  check it on the pre-change candidate and record RED or GREEN.
- Preserved: existing generic, conditional witness and projection fixtures;
  RetainedProofEquationContexts redefined as com-uyag specifies (missing,
  foreign and wrong-path roots still rejected; normal scenarios unchanged).

## Excluded

Retiring saved equations that become redundant (com-376x). Input narrowing
of the grounding APIs ([com-d4m2](com-d4m2.md), after this task).

## Completion

Scenarios above with meaningful assertions on a fixed candidate; competing
reselection removed and checked structurally; normal suite and ASan;
self-host median within the goal ceiling; independent review. com-lr5x then
closes on its fixtures.
