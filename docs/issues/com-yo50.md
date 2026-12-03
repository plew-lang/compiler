---
id: com-yo50
status: in_progress
deps: []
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
Preserve the authored equation and clause identity for signature replay
and newtype inheritance. The receiver and both trait instances are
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

## Completion

- Confirm RED and exact check/AOT/JIT success for the reproduction, the
  explicit control, and an inherited equivalent. Retain the plain
  predicate control and reject a truly missing or different equation.
- Trace the published equation and the final associated-type consumer,
  keeping trait-bound Self identity separate from the nominal receiver
  and preserving authored Self for a newtype signature.
- Keep the scope limited to predicate-derived Self. The direct occurrence
  and evidence replay boundary belongs to the parent issue.
