---
id: com-dkto
status: in_progress
deps: [com-7690]
links: []
created: 2026-12-01T07:54:53Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Retain callable clause evidence while completing projected results

## Scope and contract

The selected declaration owns the original result recipe and the where clause
that justifies each projection. Instantiate that exact clause with the
caller's tentative type arguments and proof assumptions; pass its evidence
through the result recipe and retain it with the selected call for constraint
validation. Follow [declaration-bound evidence transport](../design/generics.md#declaration-bound-evidence-transport).
The matcher may infer from a nonprojected sibling. A projection is read
through its retained clause and cannot infer its own receiver.

## Verified gap

Use the [recursive source reproduction](met-y2ec.md#remaining-contextual-result-case).
On `71c2f6b1`, the fixed carrier rejects it; the plain and seeded controls
pass. An isolated diagnostic candidate retained the trial argument
`Value = Leaf[Bool]` after the first match deferred. The admitted result
reader produced the expected fixed receiver `Leaf[caller Value]` and the
expected plain field `Maybe[Leaf[Bool]]`, but left the third field as
`Maybe[Leaf[Bool]#Parent.Output]`. Comparing the instantiated result with the
expectation still failed. No diagnostic candidate changes were adopted.

`readSourceSelectionProjectionOutput` reads the saved callable clause and
passes no selected clause proof to `readSelectedSignatureProjection`.
It can consume an equality already present in the clause, but the example
needs the selected `Child` witness and its saved parent edge. The ordinary
call constraint planner currently proves these bounds later. The static
requirement path already transports its trial proofs to that planner.

## Acceptance

- Retain the instantiated callable clause's declaration identity, exact
  receiver/trait instance and proof. Use the same proof to read the result
  and check the selected call's constraint plan. A failed proposal publishes
  no arguments, result, or witness. Remove any duplicate proof lookup for the
  clause after successful selection.
- Test an ordinary and a provided call, with the recursive fixed receiver
  as the noninterference control. Check inherited projection, missing
  prerequisite, and mismatched expected projection; keep the plain and
  explicitly seeded positives. Exercise successful final use in AOT and JIT.
- Verify the selected result and proof handoff independently; ordinary calls
  without deferred projections retain their cheap path. Apply the existing
  performance gate. Excludes new inference syntax and arbitrary reverse
  inference from associated outputs.

## WIP checkpoint

The diagnostic build `e0e6df57` passes check, AOT and JIT for the ordinary
result, the recursive provided result, and the direct result whose where
clause contains a nested projection. The ordinary missing prerequisite and
differing expected output reject; an unrelated wrong associated predicate
produces a where diagnostic. Twenty-five nearby check cases retain the same
outcomes and errors as the earlier optimized carrier. The candidate keeps the
selected root proofs and nested normalization equations with the proposal for the constraint
planner. This evidence does not certify optimized self-host performance.

Changing the nested direct control to a provided method exposed an existing
failure even with both method arguments known. Its original where clause
must be instantiated and proved before inference and replay can agree.
[com-7690](com-7690.md) owns that prerequisite. Keep this task open until
that case and independent re-review of the shared final path pass.

