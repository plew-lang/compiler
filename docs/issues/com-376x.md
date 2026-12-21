---
id: com-376x
status: open
deps: [com-ghw0]
links: []
created: 2026-12-20T09:08:36Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Retire saved projection output equations superseded by root proofs

## Pending re-scope (2026-12-21)

The root-read contract this issue implements is superseded:
[com-uyag "Revised direction"](com-uyag.md#revised-direction-2026-12-21-supersedes-the-adopted-direction-above)
(language decisions in [com-n8s6](com-n8s6.md)). Under per-term coherence an
instance reads the substituted term's unique conformance; a bound-derived
path proves existence only (`f[T: B](k#E)` must use E's override of `A`, not
the `impl B as A` edge). Rewrite the contract, competing paths and scenarios
from com-uyag's rewritten contract before starting; the module-internal
scenarios are already withdrawn (com-uyag review finding 5).

## Problem

Once instantiation reads projection outputs from root proofs
([com-ghw0](com-ghw0.md)), a saved `ProjectionNormalizationStep` that records
an output already determined by a saved root (conditional witness plans,
call-constraint plan normalizations, retained binding equations) is a second
authority for the same fact. Two authorities can disagree and must be
reduced to one.

## Scope

Exactly the rows that [com-uyag](com-uyag.md)'s inventory classifies as
redundant. Stores holding `ProjectionNormalizationStep`s, to be dispositioned
one by one: `WitnessConditionPlan.normalizations`,
`ConformanceAssociatedEvidence.normalizations`,
`ConformanceSupertraitEvidence.normalizations`,
`SelectedCallConstraints.normalizations`,
`CallableConstraintEvidence.Requirement(normalizations)` (src/Ir.pw), and the
instantiation-time replay of `AuthoredTypeViewProof` equations
(`replayFinalTraitValueView`, src/Codegen/Mono/Call.pw). For each: remove the saved equation and its producers and readers, or, if
the inventory keeps one as a cache, make it derived from and checked against
the root with a single writer. Rows kept as required stay, with the reason
recorded in com-uyag.

## Excluded

Source-time normalization under lexical assumptions that does not have a
root at that point (body checking of a generic body), unless com-uyag
classifies it otherwise.

## Completion

No consumer reads a removed equation; structural check that each remaining
saved equation has one producer and is consistent with its root; normal
suite, ASan, self-host median within the goal ceiling (removal should not
cost time; measure plan counts before and after); independent review.
