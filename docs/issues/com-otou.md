---
id: com-otou
status: open
deps: [com-dkto]
links: []
created: 2026-12-01T09:34:46Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Prove where clauses before completing projection-free contextual calls

## Contract

A contextual call result is publishable only after the original selected
callable's result and all its declared where clauses agree with the completed
arguments. The absence of associated projections in the result only changes
type matching. It does not waive the original where proof. Keep raw and
authenticated Source refusals distinct. Follow [Body Checking](../design/body-checking.md)
and [Generics](../design/generics.md#declaration-bound-evidence-transport).

## Confirmed failure

The native probe for [com-dkto](com-dkto.md) constructs a contextual invocation
of `project[T]()` with a source type that implements `Output` and lacks
`Needed`, where the declaration requires `T: Output, T: Needed`. In the
projection-free variant, change both the result's second field type and its
constructor from `Maybe[T#Output.Item]` to `Maybe[U32]`. The expected
result still supplies `T` through its first field. With the com-dkto WIP
source, the raw completion returns success and changes retained facts before
the ordinary constraint verifier could reject the call. The trace and native
probe are in meta `tmp/dkto-projection-free.yBldfVYR`. In the deferred
projection variant of the same probe, com-dkto's local constraint check
returns refusal without committing.

The Direct Matched branch of `prepareCallTemplateResult` skips the
constraint preparation used for Deferred. Check equivalent contextual
entry points that bypass preparation on an empty signature projection list.
The problem affects readiness and publication, independently of the final
whole-program refusal.

## Completion

- Reuse the same local proof preparation for every applicable contextual
  completion with declared constraints. Keep the genuinely unconstrained
  path cheap. Confirm that a selected declaration, its substitution, and
  normalizations are not reconstructed or re-queried at the final consumer.
- Cover ordinary direct accept/refuse, a projected control, and relevant
  method forms. Check refusal nonpublication at the actual entry points,
  context evaluation, source diagnostic, constraint transport to final
  consumers, and AOT/JIT for accepted cases. Verify guard behavior on
  malformed/raw inputs and use the existing performance and review gates.
- Out of scope: changing overload rules, adding reverse projection
  inference, or revisiting calls that do not use contextual completion.

