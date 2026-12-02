---
id: com-a3xs
status: in_progress
deps: []
links: []
created: 2026-12-01T13:10:57Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Carry selected evidence into fully inferred ordinary call results


## Contract and scope

The first published result of a selected ordinary free call uses the exact
callable signature and conformance evidence under the substitution already
inferred from its operands. Preserve that evidence through the operation,
expression type, final constraint plan, and execution. These calls must work
without an expected result. A supplied expected type may validate the result.
See [conformance evidence](../design/types-and-evidence.md#5-conformance-evidence)
and [body checking](../design/body-checking.md).

This is the fully inferred result producer. com-crlm covers ordinary
operand matching, and met-y2ec already covers completion when a result
introduces new bindings. Scope here is ordinary free calls whose complete
substitution is available before result publication. New generic inference
rules, nested contextual inference (met-fp1z), and method selection are excluded.

## Confirmed defect

Formal compiler `97068b0b`, self-host run
`20261201T124242-self-host-b57ae7`, refuses check and JIT for the
following valid call. The rejection is at the use of `item` as an I64.
Reversing the two caller premises makes check succeed.

```plew
trait Output { type Item type Tag }
fn choose[V](source: V, item: V#Output.Item) -> V#Output.Item where V: Output[Tag=Bool] {
    return item
}
fn consume(item: I64) {}
fn caller[V](source: V) where V: Output[Tag=Bool], V: Output[Item=I64] {
    val item = choose(source: source, item: 54I64)
    consume(item: item)
}
```

An independent control also has the same refusal with an ordinary
`I64` parameter and a diverging body, while keeping the projected result.
This isolates the defective branch from operand projection. Scratch inputs
and logs are under meta `tmp/met-y2ec-closure-review/`, with names
`crlm_operand_and_result_without_context*` and `crlm_plain_operand_result.pw`.

In `recordParametricFreeCallWithRequest`, a complete substitution reads
`selectedCallableSourceResult` without the call's available receipts.
The result reader tries a general projection closure, which can choose the
premise lacking the output equality. `prepareCallTemplateResult` exits early
on a complete substitution. The constraint plan can later prove the where
clauses but cannot correct the expression type that was already published.

## Completion

- Route initial projected result publication through the selected callable
  evidence reader and record the evidence on the same operation. Reuse any
  selected operand receipts. If the result needs a separate clause, establish
  it in the same caller scope and carry its proof rather than reopen lookup in
  a later result reader. Keep partial and complete clauses distinct.
- Verify the same projection as both parameter and result, a plain parameter
  with only a projected result, and a result distinct from a parameter's
  projection. Use both orders and an unannotated result, with a typed result
  and a wrong expected type as controls. A nonconflicting exact output remains
  optional when the generic body's subsequent use does not demand it.
- Preserve operand matching, contextual completion, Raw boundaries and the
  no-projection fast path. Verify check, executable AOT and JIT, independent
  review, and applicable self-host/performance gates.
