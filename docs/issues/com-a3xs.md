---
id: com-a3xs
status: closed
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

## Verification and review

Source `39c6ba0b` keeps the selected substitution, reads the admitted result
with the operand receipts, and records the extended receipts as partial on
the same call operation. The existing constraint planner completes the
clauses, and Mono replays the selected plan. The initial result does not
reopen ambient projection lookup after the admitted reader reports a refusal.
The refusal path authenticates the active checking session and written call.
Public Raw recording keeps its existing boundary.

The latest pre-fix fixed point `d72fa6b4` reproduced the four acceptance
failures (same, plain, distinct, and correctly annotated result). The final
candidate passed 16 accepted and six rejected cases in check, AOT and JIT.
The regression includes same-clause and separate-clause projections, both
premise orders, a symbolic result, a wrong expectation, and missing
conformance. The native contextual and Raw control succeeded after the first
implementation at `df1bc8a3`. Independent review checked the final revision,
including the authenticated refusal path and retained-plan consumption.

Formal run `20261202T024043-self-host-fb0b0c` reached generation 3 with
unchanged inputs and median 8.216938 s. In two balanced comparisons of the
fixed-point binaries, the median paired changes were +56.2/+20.9 ms on
`d72fa6b4` input and +2.9/+20.4 ms on `39c6ba0b` input. All LLVM outputs
agreed for each input. The timed phases did not isolate a cost in the result
selection path. Independent review found no established regression requiring
a change; the smaller shifts remain recorded. The existing premise scan is
only reached for an unresolved projected result equation.

Evidence is in meta
`evidence/rejection-domains/diagnostic-domain-implementation/projection-members/fully-inferred-free-result.json`.
This is the child contract. The combined
[met-y2ec](met-y2ec.md) suite and completion review remain separate.
