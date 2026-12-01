---
id: com-crlm
status: open
deps: []
links: []
created: 2026-12-01T12:11:52Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Carry projected operand evidence through direct callable selection


## Contract

For a selected ordinary callable, a projected parameter is the original
declared projection in the selected substitution. Compatible premises
for the same lexical trait instance can each provide an output. Keep
the relevant exact proof through formal parameter matching, the recorded
call, and execution. A fresh general conformance-existence query cannot
replace that decision. See [type evidence](../design/types-and-evidence.md#5-conformance-evidence)
and [body checking](../design/body-checking.md).

## Confirmed gap

```plew
trait Output { type Item type Tag }
struct Carrier[T] {}

fn choose[V,U](source: V, item: V#Output.Item) -> Carrier[U] where V: Output[Tag=Bool] {
    return <Carrier[U] />
}
fn caller[V](source: V) where V: Output[Tag=Bool], V: Output[Item=I64] {
    val value: Carrier[Bool] = choose(source: source, item: 1I64)
}
fn main() {}
```

Formal compiler `e131c933` and the subsequent result-only projection
candidate reject the call with "cannot infer all type arguments".
Reversing the caller's two premises or writing one combined premise
allows that result-only candidate to accept the program. Removing `U`
and returning a fixed `I64` still rejects the forward-order case, now
with an opaque-type mismatch. Thus return-context inference alone
does not account for the defect. `com-ssla` corrected the selected
static requirement plan; this is an ordinary free-call path.
Exact reproductions are in meta `tmp/met-y2ec-closure-review/known_projected_argument*.pw`.

## Completion

- Trace the admitted operand from the original callable signature and
  the partial substitution through ranking, contextual argument checking,
  saved proof, parameter validation, and execution. Reuse the existing
  exact projection authority and remove competing selection or
  normalization in this path.
- Verify both orders, the combined premise, a fixed return type, and
  inference of an unrelated result-only binder. Reject a wrong argument
  and conflicting or foreign proof without widening overload viability.
  Preserve fixed receiver, failed candidate isolation and unaffected
  nonprojected calls.
- Run the focused check, AOT and JIT controls with independent review and
  applicable performance gate. Changes to trait semantics and unrelated
  nested-argument inference in met-fp1z are excluded.
