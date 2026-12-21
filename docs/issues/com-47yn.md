---
id: com-47yn
status: open
deps: [com-uyag]
links: []
created: 2026-12-20T09:23:55Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Remove instantiation-time conformance searches outside first-concrete admission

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

[Instance substitution through root evidence](../design/types-and-evidence.md#instance-substitution-through-root-evidence):
below a reference site, instantiation reads roots; root producers are the
reference site (caller admission), declaration roots and sealed synthetic
plans, existential injection of a concrete type, and first-concrete admission
of trait-subject derivations.

## Rows (from the com-uyag inventory)

Each row is either shown to be a legitimate root producer (record why and
that it runs once at its reference site) or changed to read the root that
already exists:

- `providedPlacementCandidates` / `providedBodyProof` /
  `providedBodyEvidence` (src/Codegen/Mono/Call.pw), reached from
  `bodyInstanceEnvironment` when no selected proof exists ("canonical
  fallback"), and the `selectWitnessConditionEvidence` query a cache miss
  runs there (src/Codegen/Mono/Resolve.pw).
- `callArgumentConversion` existential boxing search (Mono/Call.pw) when
  reached from Mono (`enumRepackPayloadConversions`,
  `readExistentialResultPlan`): a boxed type that was generic at source must
  use the root for `G: P`, not a search on the concrete type.
- `environmentWithCallableConstraints` Declaration branch
  (src/Codegen/Check/Bounds.pw) and `checkSelectedCallableBounds`, reached from
  Mono through `prepareSelectedCallableEnvironment` and
  `existentialImplementationEnvironment`: expected to be the declaration-root
  producer; confirm it is not used where a caller's recorded evidence exists.

## Excluded

Projection substitution (com-ghw0) and abstract member proofs (com-fmbo).

## Completion

Every row dispositioned with evidence; searches that are not root producers
removed; regression controls for each changed row; normal suite, ASan,
self-host median within the goal ceiling; independent review.
