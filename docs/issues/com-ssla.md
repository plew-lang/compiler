---
id: com-ssla
status: open
deps: []
links: []
created: 2026-12-01T10:38:49Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Preserve split compatible lexical predicates when checking requirement operands


## Contract and reproduction

An associated-output predicate constrains the selected trait instance.
Compatible lexical premises for the same subject and instance may supply
different outputs. Keep the clause that proves each output through operand
ranking, selected parameter validation, and final evidence consumers.
See [types and evidence](../design/types-and-evidence.md#associated-member-selection)
and [the parent contract](met-wxn1.md#implementation-and-evidence-checkpoint).

```plew
trait Output { type Item type Tag }
trait Runner {
    fn project[T](source: T, item: T#Output.Item) -> I64 where T: Output[Tag=Bool]
}
fn caller[R,T](receiver: R, source: T) where R: Runner, T: Output[Tag=Bool], T: Output[Item=I64] {
    val value: I64 = receiver.project(source: source, item: 1I64)
}
fn main() {}
```

Official compiler `471c8df0` rejects the operand with a type mismatch.
The same refusal occurs with a separate type parameter inferred from the
expected result and remains after the contextual-clause work in
[com-otou](com-otou.md). A single premise giving both outputs is accepted
by both baseline and candidate. Therefore the failure is not contingent
on contextual result completion. Reproducers are in meta
`tmp/met-y2ec-final/OtouPredicateLexical*.pw`.

## Completion

- Isolate where the selected parameter loses the `Item` equation already
  available to the operand matcher, then retain its actual proof and scope
  through final validation. Confirm calls with and without result inference.
- Preserve wrong operands and conflicting equations as refusals. Compare
  the split compatible premises in both declaration orders and the
  combined-premise control. Validate accepted concrete use in check,
  native execution and JIT, then obtain independent review.
- Do not change conformance selection, introduce new bound syntax, or let
  ordinary operand checking recover meaning via unrelated ambient lookup.

The later diagnostic candidate still reproduces the rejection. Reversing
the two split premises, with the same projected operand and no contextual
result inference, succeeds on both the pre-repair and revised candidates.
Keep both orders as controls for the operand repair.
