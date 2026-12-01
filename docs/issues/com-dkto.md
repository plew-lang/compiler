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

## Exact predicate and proposal boundary

Independent review of `9a16f057` found a remaining order dependency. For
`project[T]() -> (value: Maybe[T], item: Maybe[T#Output.Item])` with
`where T: Output[Tag=Bool]`, an abstract caller with
`X: Output[Tag=Bool], X: Output` is refused. Reversing the two caller
premises succeeds although the constraints are unchanged. The optimized
carrier `27ebfa5d` reproduces both outcomes. The equivalent trait
requirement and the seeded provided method pass in both orders.

The contextual reader queries the root with its associated predicates
omitted and retains that answer. Resolving the complete clause would choose
the premise that proves the equality. A wrong predicate can also become a
temporary successful result visible to candidate observation before the
constraint planner rejects the call. The final source diagnostic alone
does not show that the proposal stayed private.

Prove the original clause, including its associated predicates, using the
same instantiated prerequisites as the signature. Complete the remaining
selected call obligations within the local proposal before offering its
result to a context matcher or publishing its facts. Carry a rejected
proposal's source diagnostic separately. Preserve the selected witness into
the plan, and verify both premise orders, the wrong-predicate diagnostic
and nonpublication, plus the existing direct and provided controls.

The declaration's predicate RHS can refer to an output of the same instance,
for example `Output[Tag=T#Output.Item]`. Keep that RHS symbolic for the
conformance query while interpreting the clause subject and positional
arguments. Reading its predicate through the active witness request would
re-enter the same proof. The corresponding runtime fixture preserves the
baseline's acceptance.

The raw `ContextualCallResultCompletion` probe covers an independent missing
clause after the projected result agrees. The pre-fix source attempted
publication and failed with `contextual result proof lost its selected
callable`. The new source returns the authored where-clause message without
claiming Source origin for the raw probe, and preserves the expression type,
type-argument pool, and call-table count. Context matching sees failure without
receiving a provisional result. The selected source boundary authenticates a
refusal separately from preparation.

Diagnostic candidate `6aa218e6` passes check, AOT and JIT for ten positive
fixtures and preserves both expected refusals in all three modes. The
standalone native A/B and complete internal fixture pass after the proposal
guard. Formal self-host and completion review of the final revision remain
pending. The projection-free completion path is a separate confirmed
prerequisite of the parent, tracked in [com-otou](com-otou.md); it can reuse
this task's completed callable proof preparation.

Completion review of `10dedace` found that a demanded clause confused
ambiguity with absence and the raw completion API could borrow a recorded
Source row's authority. The standard run `20261201T093641-self-host-f50c70`
was interrupted after reproducing the first defect. A shared callable
proof collector now preserves found, missing and ambiguous outcomes.
Only the private source recorder can classify a contextual refusal as
Source, and it checks the exact expression in the retained row. The public
raw completion API cannot grant that classification.

The distinction also applies when a Raw recorder handles an expression
with a source-authored row. The checking request now travels separately
from the row's authored flag. Refusal authentication checks the active
session, lexical owner, and expression. The native probe reproduces the
Raw recorder failure at `c3f87ef2` and verifies both the repaired Raw
refusal and the authenticated Source refusal.

The ambiguous projection fixture now reports the same ambiguity as the
existing ordinary bound fixture. The native absence/nonpublication probe
also exercises a genuine recorded site paired with the wrong expression
or callable. Against `10dedace` it fails on the unexpected Source
classification; after the change the full native probe passes. Ten
positive and three rejecting fixtures passed check, AOT and JIT with the
diagnostic candidate. Formal self-host remains a separate gate.

## Formal checkpoint

Standard self-host run `20261201T094725-self-host-f6be1b` at `471c8df0`
passed with unchanged inputs and reached the fixed point in generation 3.
The optimized carrier `7616a053` had an official median of 8.247155 s
(8.701451, 8.211585, 8.247155 s). The previous official median, on a
different source revision, was 8.075396 s.

On the same `471c8df0` source, five pairs after one warm-up pair gave
medians of 7.978538 s and 8.017894 s. Paired differences were -0.0136,
+0.0771, +0.0772, +0.1142 and -0.1916 s. All ten LLVM outputs matched.
The comparison did not establish a consistent slowdown. The formal
carrier passed the ten positive and three rejection fixtures in check,
AOT and JIT. Twenty-five neighboring check cases preserved outcomes and
diagnostics.

Independent completion review accepted `471c8df0`. It verified the checked
request path, the native Raw/Source A/B controls, and the retained evidence
consumed by the final plan without another proof lookup. The missing
prerequisite and mismatched output reject under the optimized carrier in
all three entry points, and the plain and explicitly seeded provided
controls pass check and JIT. Speculative observation still constructs a
local proposal and the clause receipt scan is quadratic in the number of
clauses. No reproducible regression was found in the same-source timing.

Retain the fixed-point carrier, formal logs, and compact target comparison
through the parent integration gate. The projection-free native probe
remains active in [com-otou](com-otou.md).

