---
id: com-crlm
status: closed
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

## Verification

Compiler source `97068b0b` reached the third-generation fixed point with
the adopted carrier `149aacd25456`; input manifests stayed unchanged.
Formal self-host `20261201T124242-self-host-b57ae7` measured
8.993506, 8.126589 and 8.201289 s, median **8.201289 s**. The exact
optimized candidate (SHA-256 beginning `52a389d13243`) passed 15 accepted
and six rejected fixtures in all three routes: check, native AOT and JIT.
The rejection controls use AOT compilation and fail before execution.
The matrix and exact diagnostics are under meta
`tmp/crlm-formal-fixtures.5VS4bwrO/`. A separate 25-case check comparison
with the previous compiler preserved status and diagnostics. Alternating
five measured pairs on the same frozen source `97068b0b` (one warm-up pair)
gave 7.948661 s for `e131c933` and 7.891067 s for `97068b0b`. All ten
measured LLVM outputs had the same hash. See meta
`tmp/met-y2ec-final/crlm-optimized-same-source.json`.

Native `ContextualCallResultCompletion.pw` reproduces a Raw explicit
replacement abort on `d5e31383` and passes on `97068b0b`, preserving the
selected call and substitution pool. Evidence is under meta
`tmp/crlm-native-before.377dV9bM/` and `tmp/crlm-native-after.fZOp82hQ/`.
Independent source re-review verified the lexical predicate, inherited
root readiness, stored proof boundaries, and both Raw entry guards.

The subsequent combined review found a separate failure in first
publication of a projected result with all binders known. It also occurs
with a plain parameter, independent of operand selection. It is assigned
to [com-a3xs](com-a3xs.md), a required sibling before met-y2ec closes.

Independent completion review accepted the complete operand path,
including the exact optimized matrix and native Raw contrast. It found no
performance regression in the formal history or same-source comparison.
Close this issue as resolved at `97068b0b`; the new result issue blocks
the parent only.
