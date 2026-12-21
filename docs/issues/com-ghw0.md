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

## Pending re-scope (2026-12-21)

The root-read contract this issue implements is superseded:
[com-uyag "Revised direction"](com-uyag.md#revised-direction-2026-12-21-supersedes-the-adopted-direction-above)
(language decisions in [com-n8s6](com-n8s6.md)). Under per-term coherence an
instance reads the substituted term's unique conformance; a bound-derived
path proves existence only (`f[T: B](k#E)` must use E's override of `A`, not
the `impl B as A` edge). Rewrite the contract, competing paths and scenarios
from com-uyag's rewritten contract before starting; the module-internal
scenarios are already withdrawn (com-uyag review finding 5).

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
com-uyag assigns here. Competing paths to remove (com-uyag inventory):

- the `traitPatternProof` fallback in `closeBodyProjectionTermsRecording`
  (src/Codegen/Mono/Ground.pw) when it runs for an instance (source-time
  closure under lexical assumptions is the reference site and stays);
- the Cursor path `resolveTy` -> `resolveAssocProjection` ->
  `assocBindingFor` / `concreteConformanceProof` (src/Codegen/Mono/Resolve.pw,
  an Existence query with empty assumptions), with its users `assocItemRef`
  (Iterator `Item`, Ground.pw) and `chainValueArgIndex` (Chain `Value`,
  Mono/Call.pw);
- substitution-only grounding of retained witness binds and self in
  `replaySelectedWitnessContext` (the com-lr5x defect).

## Scenarios

- RED (com-lr5x, fixtures on branch wip/com-lr5x): `for` over
  `Array[G#Mk.Out]` with I64 and String outputs and over a user
  `Bag[G#Mk.Out]` (tests/fixtures/run/for_projection_element.pw); paramTotal
  and projectionTotal of existential_inherited_binding_projection_merge.
- Root along a trait path (projection of an associated type of a bound, for
  example `G#Iterable.Iter#Iterator.Item`).
- Provided-body proof and implementation-clause roots.
- Module-internal conformance: a caller in module M passes a type whose
  conformance `impl Key as Mk` is internal to M into a generic function of
  another module that reads `G#Mk.Out`. Unverified whether today's body
  reselection misses it; record RED or GREEN on the pre-change candidate.
- View control: `G := Key#Ext` where the extension supplies the conformance;
  views are part of the type term, so this is expected GREEN before and after.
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
