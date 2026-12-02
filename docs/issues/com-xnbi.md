---
id: com-xnbi
status: closed
deps: []
links: []
created: 2026-12-02T11:18:05Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Preserve lexical bindings when completing deferred block operands


## Contract

An expectation supplied after initial call selection can finish a nested
call's operands. Any closure constructed as a result must capture the
bindings visible at its source occurrence. The prepared body owns binding
identity, declaration order, and scope. A selected callable's result context
supplies types, and its application must use that original lexical owner all
the way through capture materialization, verification, and execution.

## Reproduction

```plew
use @Std/Io only { print }

struct Carrier[Value] {
    val value: Value
}

fn delayed[Value](payload: Value) -> Carrier[Value] {
    return <Carrier[Value] value=payload />
}

fn invoke(value: Carrier[fn() -> I64]) {
    val callback = value.value
    print(callback())
}

fn main() {
    val captured = 13I64
    invoke(value: {
        val captured = 59I64
        give delayed(payload: fn() { return captured })
    })
}
```

The expected output is `59`. Optimized baseline `0a45c9eb` refuses the
inline form during check, LLVM emission, and JIT. The proposed late-call
operand handoff in [com-hqnc](com-hqnc.md) accepts it and prints `13` in both
JIT and native execution. Removing the outer declaration makes the candidate
report an undefined identifier. Binding the call to a local annotated
`Carrier[fn() -> I64]` inside the block and yielding that local prints `59`
on both compilers.

The initial recorder enters the block, selects the generic call, defers the
closure for lack of its signature, and pops the locals. The late result path
can refine the saved call, but currently starts recording its operand with
the enclosing scope active. Fix the lexical handoff at body construction.
Determine whether the existing deferral boundary can keep construction in
the original block without affecting selection. If binding access must
survive that boundary, retain only the necessary enclosing binding
identities, not a second ambient namespace or a block replay.

## Completion

- Confirm RED and exact GREEN output in check, AOT and JIT. Cover a shadowed
  name, a solely block-local name, and the typed local control. Exercise
  nested block, if and match scope, including a match-bound name, and ensure
  later or sibling bindings cannot leak into the capture.
- Preserve candidate isolation, the selected call and evidence, and
  single evaluation in source order. Trace the enclosing binding from
  source preparation to the closure capture consumed in emitted code.
  Keep unrelated inference and language changes out of scope.
- Run the focused matrix, shared-compiler performance gate and independent
  completion review. The candidate from com-hqnc is a diagnostic checkpoint
  while this prerequisite is open.

## Implementation checkpoint

Record now retains a pending operand's original lexical scope in its
construction cursor and consumes it when an expectation arrives. It uses
the existing lookup and capture writer, with restoration on either result
of the resumed recording. An empty array has no lexical scope to retain.

The checked-in focused fixture passed check, native AOT and JIT for the
original shadowing error, a nested block with only local bindings, the then
and else scopes, a match binding, and the annotated control. A separate
fixture rejects an attempted read of a sibling or later binding at the
correct reference in all three modes. The standalone reproduction previously
printed 13 in both execution modes. A second normal arm exposes the
existing type-context failure [com-ozft](com-ozft.md), which also occurs
without any capture. Performance and independent completion review are
pending.

The independent review confirmed that the descriptor, Mid and LLVM retain
the declaration target and capture mode. An escaped mutable capture and
argument evaluation order also passed. Retaining one full locals array per
pending operand could hold the same prefix repeatedly across sibling
blocks. The replacement retains a shared binding history per active body,
started lazily at first deferral. Each pending operand references its own
position, and resumption adjusts only the bindings beyond the common
prefix. A new two-argument fixture checks sibling scopes at the same
depth and verifies that the enclosing scope survives both resumptions.

The shared binding journal also retains lazily resolved globals by
declaration target. Restoring a pending row cannot discard an already
computed global type. The sibling fixture passes the global between its
deferred arguments and reads it afterwards. Development check, AOT and
JIT agreed. Generated controls with 12 pending operands and 24 common
locals, and with 64 pending operands and 256 common locals, both
compiled and produced the expected captured values in JIT.

## Resolution

Resolved on compiler source `a202e0f5d`. The final optimized candidate
reached the third-generation fixed point with immutable inputs. Formal
median was 8.275813 seconds. Six same-input comparisons against
`0a45c9eb` had a paired median of −10.1 ms and identical emitted LLVM.
The final 119 focused mode outcomes, one expected lazy unchecked-body
control, and 24 internal native profiles passed.
See the [shared verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/deferred-call-context-evidence.json).

Independent completion review confirmed the original binding and capture mode
through Mid and LLVM, verified the corrected global cache handoff, and
confirmed shared-prefix retention across multiple pending siblings.
