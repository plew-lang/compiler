---
id: com-q6xg
status: closed
deps: []
links: []
created: 2026-11-13T22:29:06Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-6e6k
tags: [frontend, mid, diagnostics]
---
# Reject unsupported explicit conversions during source checking


## Confirmed source acceptance gap

The same input passes whole-source check on both `e85e5325` and `3bf7023e`
but fails lazy execution with “internal error: program Mid preparation failed”.
The emission-only native path also fails inside Mid.

```plew
use @Std/Io only { print }
struct Slot[T] { val item: T }
fn main() {
    val converted = true as Slot[I64]
    print(converted.item)
}
```

There is no `From[Bool]` conformance for the target. See [spec/12](../../../spec/spec/03-expressions/12-operators.md)
and the [conversion handoff](../design/frontend-handoffs.md#6-conversion-and-existential-handoffs).
Source Record admits the target type and can select a factory, but the remaining
cast path proceeds to Mid without a validated conversion decision. Mid then
tests the grounded types for a primitive conversion or newtype retag and fails.
Check also succeeds for `original as Slot[I64]` with a same-type operand,
where both JIT and native fail during Mid preparation. Establish the supported
identity behavior from the spec before assigning that case an oracle.

## Completion

- Add a rejecting source fixture for the missing conversion. Check, reached JIT
  and native emission must all reject it with a source-anchored conversion
  diagnostic, with no internal diagnostic.
- Preserve admitted numeric, explicit `From`, and ordinary trait-view conversion
  controls through check, JIT and linked native. Add a generic case that retains a
  declared conversion witness through instantiation.
- Keep conversion selection with source checking and pass the selected
  conversion and endpoint facts to Mid. Target type admission is handled by
  [com-3jtd](com-3jtd.md); coordinate with the broader
  [conversion-evidence audit](com-loyb.md).
- Verify the source-to-Mid boundary and obtain independent completion review.

## Current controls and ownership

The `263a2126b` candidate still accepts the missing nominal conversion,
the `Bool` associated destination, and a fixed `1I64 as I8` under
`--check`, then fails Mid instantiation in emission and demanded ORC.
The fixed literal bypasses the old verifier's type-wide range rule because
the verifier only tests its magnitude. An unsuffixed `42 as I8` remains
contextually typed and succeeds. The existing `cast` and
`projected_selector_view` fixtures still succeed.

The source checker owns explicit conversion selection after its operand is
checked against the cast's permitted literal context. Opposite Boolean and
numeric endpoints, a non-total primitive conversion, and absence of a
declared conversion are source decisions. A symbolic destination must use
the declaration's saved equality or conversion evidence. A captured raw
or fabricated request cannot gain Source classification from the same
diagnostic. Accepted operations retain the cast kind or selected factory
and the endpoint terms. Mid reads that evidence and verifies representation
invariants without repeating source applicability. Preserve `From` dispatch
and the distinct explicit view operation. The legacy verifier and canonical
instantiator should no longer independently decide primitive applicability.

Use [com-yeua](com-yeua.md#current-boundary) for propagation of typed
failure and [com-bvfx](com-bvfx.md) for the remaining verifier input audit.
The fix must demonstrate whole-source check and demanded AOT/ORC on
the negative controls, retain ORC's untaken-body behavior, and cover raw
classification, cached refusals, numeric context, and positive nominal,
symbolic and view conversions.

`cast_from_generic_bound` is the positive control. The current compiler
accepts the declared `T: From[I64]` in check, but converts neither native
nor ORC. A local primitive-only experiment rejected the three negative
cases at body checking and preserved the concrete numeric, projected
numeric, and concrete factory positives. It also rejected this valid
generic case. Source Record needs the canonical Core `From` requirement
selection already used by `try`. The cast supplies its evaluated operand
to the ordinary static-call template. The `try` adapter separately supplies
the error payload. Both use the retained proof rather than a factory
name query or a concrete instance fallback.

The inverse control is a `factory(from: Bool)` on a nominal target
without `From[Bool]`. The baseline accepts the cast in all three modes,
even though the factory label supplies no trait conformance. Preserve
ordinary JSX factory calls while making `as` select the Core requirement.
[Baseline and prototype evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/explicit-cast-source-check-baseline.json).

`8e548c6c2` extracts the Core requirement selector from the existing
`try` adapter. All 27 paired try controls retained their status, failure
domain, error text and ORC output. The independent source review found
no added traversal on this path. The remaining cast adapter must carry
the operand's real call-argument source into ordinary preparation and
Mid. Include a nested cast, a cast used as a call argument, and an
effectful operand which must execute once. Show ordinary JSX factory
success separately from the missing-conformance rejection.

The cast's successful result must reach call and storage readers as an
ordinary newly produced value when a `From` witness is selected. Keep
primitive casts and callable conversions distinguishable before place and
ownership readers examine the operand. Treating every surviving `Expr.Cast`
as transparent would classify a factory-produced place or unique result
as a capability of its original operand. For a projected numeric target
also preserve `42 as T#Project.Item`, where lexical evidence equates it to
`I64`. The current baseline and primitive experiment preserve both that
case and the separate ordinary JSX factory.

An unavailable or malformed Core trait, an unresolved endpoint and a
proof query's own failure do not prove invalid source. Keep those
results distinct from a source-authored cast with no applicable conversion.
The same-type shortcut in the `try` error path is specific to error
propagation. A same-type nominal explicit cast still needs its own
applicable `From` witness.

## Implementation checkpoint

`7c139c746` records the primitive operation and the Core `From` call site
in the source owner's facts. The legacy cast factory name selection and
the later source applicability check were removed. The ordinary
initializer, nested argument, and generic call routes consume the saved
call. Mid instantiation consumes the saved primitive kind.

Independent review found that a nominal `From` also supplies ordinary
argument context for an unsuffixed numeral or empty array. The follow-up
uses Core instance discovery only when the operand is still contextual.
It ranks with the existing requirement argument matcher, admits the exact
instance once its operand is typed, and retains the chosen operation.
Controls cover both contexts and ambiguous compatible integer types.
Deferred refusal provenance holds the authored lexical path if the
operand does not yet have an expression owner.

The contextual path uses the same demand predicate as ordinary call
arguments. A second independent review caught the regression for
`[1, 2] as Slot` with `Slot: From[Array[I64]]`, which the previous
literal-or-deferred-shape test missed. The ordinary argument fact covers
this case without inventing a cast-specific list of expression shapes.
The pre-existing early `F64` choice for decimal literals is tracked with
[the numeric-context work](com-s922.md).

## Verification

The final source revision is `8b4f05db3`. The normal dispatcher passed
13 cast rejections and 10 execution controls. Check, AOT, and ORC
passed all 66 mode controls, including dormant ORC body behavior.
The independent review reproduced the nonempty array fix. The
`call-inference` private suite passed Raw, cached refusal, changed
target and changed lexical ancestor controls. Ordinary JSX factories
retain their previous behavior.

The standard optimized build of `7c139c746` passed. A warm three-pair
LLVM emission comparison on identical `8b4f05db3` sources measured
8.067196s for `c02751121` and 8.089726s for the cast handoff
compiler. The contextual follow-ups and whole phase gates retain
their separate final fixed-point measurement.
[Executable evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/explicit-cast-source-check-verification.json).

## Projected target control

On the compiler pinned for newtype removal (`6973b554c`), `I32 as T#Project.Item` executes in native and JIT when `T#Project.Item = I64`. Substituting `Bool` for `I64` in the binding, where-clause, and result allows `--check`, but AOT and ORC fail during Mid preparation (cast rvalue tag 7). Writing `as Bool` directly rejects at the source boundary. Retain these three contrasts when centralizing conversion selection for the existing unsupported-conversion task. The ordinary projected positive is registered in `projected_selector_view.pw`.
