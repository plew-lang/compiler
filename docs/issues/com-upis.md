---
id: com-upis
status: in_progress
deps: []
links: []
created: 2026-11-30T08:18:10Z
type: task
priority: 1
assignee: Koji Murata
parent: met-g53w
tags: [frontend, generics, verification]
---
# Separate existential box formation from generic member instantiation

## Contract and observed separation

[Spec08's existential member rules](../../../spec/spec/02-type-system/08-traits.md#呼べるメンバ呼べないメンバ使用箇所で診断)
separate forming an existential from selecting and checking a used member.
[met-g53w](met-g53w.md) recorded a generic witness formation problem without
an owning investigation. On the phase-three fixed-point carrier built from
`eb051257` (SHA prefix `5afeca248eff`), the following otherwise unused
existential fails both check and JIT.

```plew
trait Erased {
    fn identity[Value](value: Value) -> Value
}
struct Concrete {}
impl Concrete as Erased {
    fn identity[Value](value: Value) -> Value {
        return value
    }
}
fn main() {
    val erased: any Erased = <Concrete />
}
```

The failure is “existential witness has an unbound implementation parameter”
at the implementation declaration. A nongeneric member of the same shape
works through the existential. Direct generic invocation also works and
returns 1. The same generic invocation on `any Erased` presently fails
with a type-mismatch diagnostic, even with an explicit `I64` destination.
That failure is separate from the unused-member formation failure.

## Questions and exit

- Trace the box and witness constructor through its final consumer. Determine
  why formation demands the method's own arguments before there is a call.
  Include box-only and a successful nongeneric call on a mixed interface
  containing an unused generic member. Preserve the call-time Self restrictions.
- Separately determine which direct generic existential invocations already
  have a supported route and where the failing call loses its method
  arguments. Classify unsupported behavior separately from existing-path
  defects. Record and obtain any needed design or scope decision before repair.
- Produce a fixed-input reproduction and disposition for each crossed boundary.
  Assign any required implementation with explicit dependencies and independent
  review. Close the investigation only after both paths have an evidenced owner.

This is distinct from rigid substitution of a selected static requirement
in [met-y2ec](met-y2ec.md). It does not authorize adding generic existential
dispatch as part of that repair.

## Source trace and disposition

`prepareExistentialBox` preserves the selected conformance and iterates all
interface slots. `prepareExistentialMember` checks static-member and hidden
Self availability, then asks `existentialImplementation` to supply every
implementation binder from the concrete conformance's map. The map can carry
receiver/impl arguments but cannot carry the generic method's call-time
arguments. The unchecked assumption causes the failure even for an unused slot.
The prepared vector already has explicit absent slots. Final publication
preserves them and LLVM emits null entries while keeping the copy/drop prefix
and positional offsets.

Direct generic method invocation is absent from the current execution path.
Ranking can temporarily bind a method parameter, but the dynamic template
retains only trait, slot and interface root. Source parameter/condition readers
and final selection have no retained method argument vector. LLVM loads the
single pointer and signature for that fixed slot. A valid generic call would
need method-instance selection and prepared adapter evidence as well as a
source signature. The failure is not an overload-oracle reason to forbid the
call in the language.

The finite phase-three formation and unavailable-call diagnostic repair is
assigned to [com-yexk](com-yexk.md), now required by met-g53w. Direct generic dispatch
design is assigned to [com-nkn6](com-nkn6.md) outside the phase-three gate.

Independent read-only review at `ef3ef08a` traced the authored member scope
through `Codegen/Mono/InterfaceEvidence.pw`, `Codegen/Mono/Call.pw`, and the
LLVM vtable in `Backend/Llvm/Any.pw`. It confirmed that formation can reuse
the absent-slot representation under the existing design. The call-site guard
must reject a generic method even when its immediate ABI uses concrete types.
The review also confirmed that [met-30q7](met-30q7.md) is the distinct
implicit-opening oracle. The exact mixed fixture and candidate outcomes are
required inputs to the repair, not proof of generic invocation support.
