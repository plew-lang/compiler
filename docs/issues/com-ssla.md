---
id: com-ssla
status: closed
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

## Active regression controls

The formal `1c999e37` compiler still rejects the forward order and accepts
the reverse order. The run fixture `requirement_split_predicate_operands.pw`
exercises both orders with a concrete reporting implementation and checks
both projected operand positions. It fails on the forward call on that
fixed compiler. Removing the callee's `Tag=Bool` predicate makes the
two-order control pass. Keep that distinction when isolating the producer
and final consumer. The contextual-result counterpart, conflicting-output
and wrong-operand controls remain required.

### Verified cause and candidate

Argument selection already retains the proof that reads the projection.
The builder for a partial requirement choice previously matched only
exact full where clauses. It chose the proof of `Tag=Bool` when making the
plan and discarded the evidence used to read `Item`. The final parameter
reader then reconstructed its input from the full clause proof alone.
The same retained plan now carries the distinct projection proof for
these earlier argument selections, while validating its scope and
equivalent derivation before freezing it. Full-clause and projection
evidence are gathered in one pass over the selected receipts.

The run fixture now includes both split orders, a combined premise and a
return-context case. The exact previous formal compiler fails the first
split order. The diagnostic build passes check, AOT and JIT and prints
42, 42, 42 and 43. Both negative fixtures still reject in all three modes
with the previous diagnostics. Check and AOT reject conflicting caller
premises at method applicability. Demand-driven JIT rejects the
unsatisfied where clause before entering the conflicting body. An
additional 25 nearby checks match the previous compiler's status and
messages. Meta scratch evidence:
`tmp/com-ssla-checked.cH1ppKSD` and
`tmp/met-y2ec-final/ssla-comparison.json`.

## Resolution

Independent review of `e131c933` followed the retained split proofs
through call preparation, frozen plan, final operand checks and concrete
requirement execution. It confirmed that a projected operand can match
while an incompatible associated-output predicate still rejects the call.
The selected projection proof only supplements signature reading; it
does not replace the authority for the complete where clause.

Formal run `20261201T113809-self-host-383022` passed at fixed point
generation 3 with immutable inputs and median 8.273125 seconds.
The measured compiler SHA256 is
`64e015dfbcc6cae8829e067a86433ccfab80958d7965bd5a084803110cc28bf5`.
Same-source alternating samples gave old/new medians 8.036591/8.095119
seconds, a paired median change of +0.034441 seconds and all ten LLVM
outputs identical. Independent review did not establish a regression
from these spread and order effects. It noted an avoidable exact-receipt
comparison, to remove in the continuing callable evidence work before
the next formal run. The retained comparison is in meta
`tmp/met-y2ec-final/ssla-optimized-same-source.json`. Keep the formal
compiler and adjacent std for the parent gate and the exact prior
formal compiler for comparisons.
