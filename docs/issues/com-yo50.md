---
id: com-yo50
status: closed
deps: [com-isam]
links: []
created: 2026-12-02T14:57:47Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-k93s
tags: [frontend, generics, verification]
---
# Interpret nominal Self in associated predicates before signature projection checks


## Contract

A method's associated-type predicate can name the nominal receiver as
`Self`. If that predicate supplies the result of a projection inside another
exact trait instance, interpret its right-hand term with the lexical
receiver before checking type dependencies and reusing the evidence.
Preserve the authored equation and clause identity for signature replay.
This task resumes after [newtype removal](com-isam.md) and covers ordinary
nominal receivers. The receiver and both trait instances are
already determined in the reproduction; this is not additional inference.

## Reproduction

```plew
use @Std/Io only { print }

trait Key { type Member }
trait Child[Input] { type Item }

struct Wrapper[Value] { val value: Value }
struct Identity[Target] {}

impl[Target] Identity[Target] as Key { type Member = Target }
impl[Value] Wrapper[Value] as Child[Wrapper[Value]] { type Item = Value }

impl[Value] Wrapper[Value] {
    fn get[KeyType](key: KeyType) -> Wrapper[Value]#Child[KeyType#Key.Member].Item where KeyType: Key[Member = Self] {
        return self.value
    }
}

fn main() {
    val wrapper = <Wrapper[I64] value=91I64 />
    print(wrapper.get(key: <Identity[Wrapper[I64]] />))
}
```

Expected output is `91`. In the formal `a202e0f5d` carrier and the
[met-k93s](met-k93s.md) direct-projection trial, the program rejects with
“unresolved declaration type has no lexical parameter dependency.”
Replacing `Member = Self` with `Member = Wrapper[Value]` passes and prints
`91`. A method with the same predicate but a plain `Value` return type
also passes. The refusal persists when the direct-projection replay
unconditionally receives the lexical receiver. It also persists without
any supertrait edge.

Trace the output read of the saved `Key` equation through signature
projection normalization and declaration dependency validation. In
particular, determine where a raw predicate output escapes the receiver
interpretation of its enclosing signature. Do not weaken dependency
validation or make the final consumer redo trait selection.

## Current reduction

The generation-2 fixed-point carrier for `6973b554c` reproduces the refusal.
The explicit `Wrapper[Value]` contrast passes the same check. Instrumenting a
separate compiler snapshot shows that the failing assumption is reached before
the outer projection is interpreted. Its retained where predicate passes the
bare nominal `Self` term to `scopedTypeDependencies`: the term has no binder,
children, or projection equation. The current check correctly rejects that
raw leaf as unbound. The lexical method owns a nominal receiver independently
of the trait-Self binder slot.

Use the exact lexical owner to distinguish nominal `Self` from trait Self,
and check the consumer of the interpreted type. In a scratch trial, resolving
the leaf only for dependency checking removed the first diagnostic. The next
consumer then rejected the outer projection's exact trait instance. Signature
admission grounds each written argument before replaying saved projections;
a predicate can introduce raw `Self` as the result of that replay. Trace both
validation and projection matching through one scoped interpretation of the
retained equation. Keep the authored RHS available for proof-integrity checks.
The dependency-only trial is unadopted.

## Scoped equation experiment

In an isolated build, using the lexical receiver for dependency checking, the
initial trait selector, and the retained graph root and edge interpretation
accepts the direct and inherited projections. The explicit receiver and
plain-predicate controls also pass. All four produce `91` in linked AOT and
ORC. A different associated equation still rejects at the exact-instance
conformance check. Applying the receiver only to the initial selector did
not suffice. The prototype applies substitution in multiple consumers;
it is experimental evidence for a shared scoped interpretation.

A newtype control uses the plain return type with the same `Member = Self`
predicate. `Brand = Wrapper[I64]` accepts `Identity[Brand]` in check and
rejects `Identity[Wrapper[I64]]` in the trial. The accepted form fails JIT
on both baseline and trial, with the baseline also failing AOT emission.
`inheritedBodyEnvironment` grounds the original callable bound with the
physical receiver before validating the proof retained by the inherited
call. Trace that public-signature/body handoff to verify the exact
predicate and proof being compared. Preserve the authored substitution
distinction specified for newtypes.

The trace confirms that the public rule expects `Key[Member = Brand]` and
its retained proof is valid. The inherited body checks the same proof
against `Key[Member = Wrapper[I64]]`, which the proof does not establish.
The plain return type reproduces the failure independently of nested
projection matching. A further source probe has `get` return `key.read()`
as `Self`, making the where equality an input to the body rather than an
unused bound.

The then-current newtype specification substituted authored signature Self with
the newtype. The
[body handoff contract](../design/frontend-handoffs.md#9-abi-ownership-and-intrinsic-consumers)
keeps the original body's lexical Self. It does not say how to handle a
where predicate that is valid only on the public side. Keeping both
obligations requires an explicit rejection boundary when the body
obligation cannot be discharged. Allowing the public proof alone requires
a defined adaptation for evidence used by the body. Selection of either
policy was pending at this experiment. [The removal decision](../../../spec/decisions/remove-newtype.md)
supersedes both alternatives. The pre-removal observations remain useful evidence
about the boundary between the inherited control and the ordinary case.


## Fixed post-removal baseline

The fixed-point compiler from [newtype removal](com-385s.md),
product `0048900d6`, rejects `nominal_self_predicate_projection` and
`nominal_self_predicate_supertrait` before resolving the enclosing trait
instance. The diagnostic is `unresolved declaration type has no lexical
parameter dependency`. The ordinary controls with an explicit nominal
receiver and with a plain return type pass. The
`nominal_self_predicate_wrong_instance` comparison fails at the exact-trait
instance source check as intended.

The independent review added `nominal_self_predicate_missing_import`. The
fixed-point baseline classifies the missing import as a Source refusal. The
first lowering trial retained the diagnostic text but lost that classification
by replacing the written operand. The retained source recipe and the resolved
predicate now have separate readers. An open predicate without nominal `Self`
must retain its type term without rebuilding views.

## Completion

- Confirm RED and exact check/AOT/JIT success for the ordinary nominal
  reproduction, the explicit-owner control, and the projection through an
  inherited trait. Retain the plain predicate control and reject a truly
  missing or different equation.
- Trace the published equation and the final associated-type consumer,
  keeping trait-bound Self identity separate from the nominal receiver
  and preserving authored Self and its clause identity for signature replay.
- Keep the scope limited to predicate-derived Self. The direct occurrence
  and evidence replay boundary belongs to the parent issue.

## Verified outcome

`a574a35a5` interprets nominal `Self` when preparing its own method predicate
and keeps the written operand and source recipe for diagnosis and replay.
The same prepared clause serves direct, inherited and nested projections.
Actual AOT and ORC pass those cases and both ordinary contrasts. Missing or
wrong equations and the unimported type retain their Source refusals. A raw
control verified both declaration adapters, clause identity and the distinct
authored and semantic terms.

Independent review accepted the scope. The official second-generation fixed
point measured 8.099949 seconds. Same-input comparisons differed by about
12–18 ms in paired medians with identical LLVM output and mixed individual
differences. The larger difference between formal benchmark runs remains
unattributed. The [evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/nominal-self-predicate-verification.json) records both comparisons. Continue the direct projection graph at [met-k93s](met-k93s.md).
