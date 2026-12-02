---
id: com-3ll9
status: closed
deps: []
links: []
created: 2026-12-02T06:29:58Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Carry projected operand evidence through direct method selection


## Contract and scope

A selected direct method uses its admitted operand patterns and fixed
receiver/impl/Self bindings. Compatible where predicates for one trait
instance constrain the same conformance regardless of predicate order.
Keep the exact selected parameter evidence through source ranking,
verification, the call constraint plan, and concrete execution.
See [Where clauses](../../../spec/spec/02-type-system/06-generics.md#where-句),
[conformance evidence](../design/types-and-evidence.md#5-conformance-evidence)
and [selected operations](../design/body-checking.md#5-selected-operations-and-evaluation).
This is a sibling of [com-33v7](com-33v7.md), which owns the first result
publication of an already selected method. [com-crlm](com-crlm.md) closed
the free-function path. Exclude new inference rules and nested call context.

## Reproduction

On the formal baseline `39c6ba0b` and the com-33v7 development candidate,
the following valid program rejects at the call with
“no matching method for this argument list”. The result is plain I64.
The compound case with a projected result (as in com-33v7) also rejects
before result publication. Reversing the two where predicates or combining
them into `V: Output[Tag=Bool, Item=I64]` passes the check for that compound
case on both compilers.

```plew
trait Output { type Item type Tag }
struct Input {}
impl Input as Output { type Item = I64 type Tag = Bool }

struct Reader {}
impl Reader {
    fn project[V](source: V, item: V#Output.Item) -> I64 where V: Output[Tag=Bool] {
        return 55I64
    }
}

fn forward[V](source: V) where V: Output[Tag=Bool], V: Output[Item=I64] {
    val reader = <Reader />
    val result = reader.project(source: source, item: 55I64)
}

fn main() { forward(source: <Input />) }
```

The candidate rejects even if result typing is unused. Locate where
the Direct-method operand match stops passing the admitted projection
and its original roots. Compare free-call projection preparation
(`TypeRecovery.pw::matchFreeOperands`) with method preparation and ranking
before changing code.

## Completion

- Show check, AOT and JIT RED/GREEN for both orders and the combined clause.
  Use plain and projected results, correct and wrong operands, a symbolic
  operand, and receiver-bound and method-bound type arguments.
- Route Direct-method projected operands through the shared admitted
  pattern and receipt machinery. Preserve receiver applicability evidence,
  inference boundaries, Source/Raw classification and nonprojection cost.
  Keep candidate-local proofs private until the operation is selected.
- Verify final executable argument and result, with free/StaticMethod
  controls, self-host/performance and independent review.

## Implementation checkpoint

Free functions and direct methods now prepare projected parameter recipes
for the same operand matcher. The method path keeps its fixed receiver
substitutions separate from unresolved method-owned slots. The winning
candidate carries its argument substitution, clause receipts and
normalizations through operand contexts, omitted associated receivers,
operation recording, Verify and the final constraint plan. Explicit Raw
adapters and the common direct-call writer reject replacement of a call
that already holds selected evidence. Factory matching retains its existing
path.

The frozen pre-fix compiler `d9c01b62` rejects the checked-in acceptance
fixture at the ordinary method call. The development candidate passes the
same input across check, native AOT and JIT, with exact output. It exercises
both premise orders, a combined clause, a symbolic argument, a receiver-owned
projection with an unsuffixed argument, an omitted generic qualifier,
a contextual result binder and a record containing the fixed Self. The
wrong Bool operand is still rejected. The focused matrix passes 19 accepted
and nine refused cases in all three modes. Independent review checked the
fixed-term keys, lexical Self binding, contextual and Verify readers, and
Source/Raw replacement boundaries. Formal fixed point and performance are
still required.

The latest optimized candidate, `cff6eaef`, reached generation-three
fixed point with immutable inputs in
`20261202T080215-self-host-f18c7c`. The samples were 8.882324,
8.143774 and 8.111316 s (median 8.143774 s). The matched compiler
comparison and final target gates are pending.

The parent review found one remaining Direct-method handoff within this
issue. When a binder remains open for the expected return type,
`inferMethodEnvironmentWithOrigin` prepares the entire parameter
list again even after a selected operand receipt. In its symbolic branch
this can query already proved projections without the retained clause.
The checked-in `Reader.delayed` case reaches the partial-substitution
route. A focused check additionally passed on `cff6eaef` with
`payload: R`, call argument `payload: 55` and result context
`Carrier[I64]`; `Carrier[Bool]` rejected. Preserve these outcomes
when removing the competing reconstruction. A rank-2 match may still
have contextual operands, so carry the partial substitution and finish
remaining context from the admitted selected signature, as the free
call path does. Do not treat rank as proof that all argument expressions
are complete. Confirm the absence of the duplicate lookup in a focused
probe and re-run the acceptance matrix.

The six-block fixed-input comparison on `cff6eaef` measured paired
median -35.493 ms from `db2fb3af` to `cff6eaef`, and +0.205 ms
from `d9c01b62` to `cff6eaef`. Input hashes were unchanged.
The generated LLVM changed only by a consistent one-to-one renaming
of 1,746 internal generic body symbols (the receiver term index
component). The compiled program and all other IR bytes matched
after that renaming. See the
[recorded comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/direct-method-evidence.json).

An instrumented baseline counted two legacy argument reconstructions
per selected `Reader.delayed` call. Repeating the probe with the guard
on the inference entry produced none. On both probe builds the
contextual I64 payload passes and Bool is rejected. The existing
acceptance fixture now prints the actual value of an unsuffixed operand
whose type is established by the expected result. Source recording
carries the selected partial binding without reading the legacy
parameter patterns and uses the completed admitted signature to
supply operand context.

## Completion

The final compiler source `6ee55e10` reached the third-generation fixed
point with immutable inputs in `20261202T084139-self-host-a071bb`.
Official samples were 8.781572, 8.273711 and 8.293872 s (median
8.293872 s, below the 8.5 s ceiling). The 150 ms increase from the
preceding formal median did not reproduce when holding inputs fixed:
six paired measurements gave -2.222 ms with identical LLVM bytes.
Holding the previous compiler fixed across the two source inputs gave
+0.373 ms. These measurements establish neither a compiler slowdown
nor a source-growth effect large enough to explain the formal difference.

The optimized compiler passed 19 accepted and nine rejected cases across
check, native AOT or AOT refusal, and JIT (84 results), including exact
output from the contextual I64 payload. Its contextual Bool contrast
rejected in all three entry points. Both original recursive Provided
controls passed check, JIT and emission. The native internal exercise
confirmed Raw cannot replace the selected evidence; the executable
exited zero with the expected marker and empty stderr.

The independent final source review verified that receipt ownership and
fixed/forwarded-substitution checks precede the new guard, normal
argument contexts use the completed admitted signature, and the Raw,
diagnostic candidate, Provided and factory paths retain their existing
entry behavior. There were no additional fixes required in this scope.
Parent integration and the separate abstract Provided failure remain
with [met-y2ec](met-y2ec.md) and [com-k6io](com-k6io.md).
