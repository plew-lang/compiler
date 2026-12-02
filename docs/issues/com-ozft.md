---
id: com-ozft
status: closed
deps: []
links: []
created: 2026-12-02T11:28:22Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Apply available result context before comparing deferred branches


## Contract

A parameter of the selected outer call supplies an available expected type
to every value-producing arm. Apply that context through the saved inner
call result to its deferred operands. Keep source-order inference:
a committed earlier arm may inform later arms, but an unbound callee
parameter or an incomplete result is not such a commitment. Later arms
cannot retroactively pick the first call's overload.
See [body checking](../design/body-checking.md#3-contextual-inference-and-commitment).

## Reproduction

```plew
use @Std/Io only { print }

struct Carrier[Value] { val value: Value }

fn delayed[Value](payload: Value) -> Carrier[Value] {
    return <Carrier[Value] value=payload />
}

fn invoke(value: Carrier[fn() -> I64]) {
    val callback = value.value
    print(callback())
}

fn main() {
    invoke(value: if true {
        give delayed(payload: fn() { return 31I64 })
    } else {
        give delayed(payload: fn() { return 37I64 })
    })
}
```

Both the late-result checkpoint from [com-hqnc](com-hqnc.md) and the
lexical-scope checkpoint from [com-xnbi](com-xnbi.md) reject this input
in check, LLVM emission, and JIT with a type mismatch in the second call. There
are no captures in this example. Trace shows the first call's parameter
binding completing to `fn[I64]`, while the second call ends up checking
its argument with the unresolved callee-owned `Value`. A `match` with two
value-producing arms has the same result. An empty-array operand instead
of a closure is rejected because its incomplete context is considered
non-array. Explicit closure return annotations, or an externally annotated
`Carrier[fn() -> I64]` binding for the whole branch expression, succeed.

Inspect initial per-arm result publication, construction-time propagation
of the outer expectation, and which arm facts the normal block/arm
compatibility check treats as committed. Keep one owner for the rule
that applies expectations. Reuse selected-call recipes; no AST replay,
overload reselection, or cross-arm backward inference.

## Completion

- Check/AOT/JIT verify two normal arms in both `if` and `match`, including
  no captures, captured arm-local or pattern-local bindings, and empty
  arrays. Assert distinct runtime results by running both paths.
- Preserve cases with an independently typed first arm, a single normal
  arm, an outer annotation, and a genuine arm type mismatch. Verify that a
  later arm does not rescue an earlier ambiguous one without an available
  expectation.
- Trace the deferred/committed distinction through the shared block
  result boundary and verify the saved selection as consumed. Run focused
  regressions, formal performance and independent review.

## Development verification

The unmodified lexical-scope candidate rejected the minimal accepted input
during check, LLVM emission and JIT. Record was promoting the nonzero
provisional result of an unresolved call to the shared block expression's
type. A later arm read that type as its expectation. The shared value-block
writer now consults the producer's contextual readiness before publishing
an independently inferred term. An enclosing expectation still reaches all
normal yields through the existing saved-call completion path.

In the development candidate, the accepted fixture exercised both outcomes
of if and match with closures and empty arrays, the match-bound capture,
a previously determined first arm, and an annotated integer result.
Check/AOT/JIT agreed. The two rejection fixtures confirm the diagnostic for
a genuine conversion mismatch and for the first ambiguous call without
external context. The adjacent deferred capture and call-result fixtures
passed in all three modes. Formal performance and independent review follow.

The independent source review confirmed the result handoff and reproduced
RED to GREEN for nested value blocks and an if nested inside a constructed
argument. It also found repeated recursive yield scans. Record now retains
inferred contextual readiness alongside the checked block result; outer
blocks can read it without walking those yields again. Refinement publishes
a fresh block result. The expanded fixture includes observable execution of
each array arm and a whole-branch annotation of the same closure carrier.
An inferred nominal construct that fails even in a single argument has a
separate existing owner in [com-hu03](com-hu03.md).

## Resolution

Resolved on compiler source `a202e0f5d`. The final optimized candidate
reached the third-generation fixed point with immutable inputs. Formal
median was 8.275813 seconds. Six same-input comparisons against
`0a45c9eb` had a paired median of −10.1 ms and identical emitted LLVM.
The final 119 focused mode outcomes, one expected lazy unchecked-body
control, and 24 internal native profiles passed.
See the [shared verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/deferred-call-context-evidence.json).

Independent completion review confirmed cached inferred readiness and fresh
rows on refinement. The previously flagged repeated inferred-block scans
are eliminated. The fixture confirms both execution paths, annotation,
earlier-committed context, real branch mismatch, and no backward inference.
