---
id: com-crlm
status: in_progress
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

## Implementation checkpoint

Free-call ranking retains unresolved authored parameter occurrences with the
candidate-local substitution. Projection-root evidence is separate from proof
of the full where clause. A root waits until its own inputs are known, even if
an inherited terminal projection no longer mentions some of them. Completed
operands retain their exact proof and equation; fresh raw proposals do not
borrow or publish evidence on a recorded site. Before the whole-call plan is
complete, an operand without a receipt can still use the equality written in
its own declaration. This equation carries no caller receipt. The final plan
independently checks the whole clauses. An explicit raw replacement of an
evidence-bearing row is refused before changing the operation or the
substitution pool.

The new run fixture covers split premises in both orders, the combined premise,
a fixed result, a sibling binder in a record, a receiver fixed by the expected
result, separate lexical and caller-derived outputs under the same or independent
clauses, and an inherited root whose argument is inferred from an operand in either position.
Wrong operand type and conflicting lexical outputs are rejection controls.
The initial operand candidate also rejected mixed independent clauses and the
inherited root before the final argument was available. The fixes were checked
against those original reproducers before adding both to the shared fixture.

The focused check/AOT/JIT matrix passed on the candidate before the final raw
guard and legacy rank preservation. The final revision still needs independent
completion review and an immutable-input formal self-host result.
