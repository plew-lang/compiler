---
id: com-hqnc
status: closed
deps: [com-xnbi, com-ozft]
links: []
created: 2026-12-02T10:21:24Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Apply saved call operand context after late result completion


## Contract and distinction

Use the [prepared operand and result context contract](../design/body-checking.md)
to finish a selected nested call when its parent's parameter supplies the
expected result. The result completion supplies any remaining callee-owned
substitutions. Complete contextual operands from the same saved signature
before closed-value checks, preserving any selected receiver and where
evidence. No overload reselection, backward inference from later siblings,
or new language feature is part of this task.

This is independent of the receiver projection defect in
[com-npmq](com-npmq.md). It is an execution prerequisite of
[com-k6io](com-k6io.md), whose selected projected Provided operand must
coexist with a contextual operand awaiting result completion. The zero-argument
projected-record context in [met-fp1z](met-fp1z.md) has its own input boundary.

## Reproduction

Both the optimized `6ee55e10` and `0a45c9eb` compilers refuse this source
in check with “cannot establish this value's type from the available
context”. Replacing the last statement with
`val result: Carrier[Array[I64]] = delayed(payload: [])` followed by
`consume(value: result)` succeeds in JIT and prints `0` on both.
Moving the generic callable to an ordinary nominal method reproduces the
same check refusal and annotated-binding success. The projected Provided
candidate also passes the annotated binding and refuses the inline empty
array, although an inline unsuffixed scalar already succeeds.

```plew
use @Std/Io only { print }

struct Carrier[Value] { val value: Value }

fn delayed[Value](payload: Value) -> Carrier[Value] {
    return <Carrier[Value] value=payload />
}

fn consume(value: Carrier[Array[I64]]) {
    print(value.value.count())
}

fn main() {
    consume(value: delayed(payload: []))
}
```

## Completion

- Confirm genuine failure in check, AOT and JIT for the inline example and
  success with the existing contextual binding. Include a known nonempty
  operand, wrong operand type, closure, nominal method and projected
  Provided controls. Verify the produced values in the accepted programs.
- Trace late result publication and the operand context in
  `recordExpectedCallResult`, `recordSemanticExprExpectedResultCore`
  and `recordSelectedCallArgumentContextsWithOrigin`. The subscriber that
  consumes the completed result must trigger construction of still-pending
  operands before checking the parent. Reuse the selected recipe and proof
  rather than calling ranking or reconstructing a signature from spelling.
- Preserve transactional candidate isolation, lexical/source origin,
  and left-to-right runtime argument evaluation. Carry evidence and types
  into verification, Mid and execution. Run performance and independent
  completion checks.

## Checkpoint

The late completion path reaches operands from the selected signature. The
development candidate passed 104 focused check/AOT/JIT outcomes, the lazy
unchecked-body control, and 24 native profiles. Independent review found
a missing lexical-scope handoff for deferred closures in value blocks.
Execution confirmed the wrong capture in JIT and native. The evidence,
controls, and prerequisite are recorded in [com-xnbi](com-xnbi.md). Formal
performance and completion review are pending.

## Resolution

Resolved on compiler source `a202e0f5d`. The final optimized candidate
reached the third-generation fixed point with immutable inputs. Formal
median was 8.275813 seconds. Six same-input comparisons against
`0a45c9eb` had a paired median of −10.1 ms and identical emitted LLVM.
The final 119 focused mode outcomes, one expected lazy unchecked-body
control, and 24 internal native profiles passed.
See the [shared verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/deferred-call-context-evidence.json).

Independent completion review traced saved callee, proof, signature and
argument order through Source and Raw construction, Mono and Mid. It
confirmed the lexical restoration and delayed-result dependencies.
