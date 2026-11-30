---
id: com-yexk
status: in_progress
deps: []
links: [com-nkn6]
created: 2026-11-30T08:22:56Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-g53w
tags: [frontend, generics, verification]
---
# Keep unused generic existential members out of fixed witness adapters

## Guarantee

[com-upis](com-upis.md) separates the existing formation defect from direct
generic invocation. A valid concrete value can be boxed with its selected
conformance even when the interface contains a generic method. A member with
an open method binder gets no executable adapter in the existing fixed-slot
ABI. Its position is retained. Nongeneric members still resolve and execute
using their original slots, including members that follow the open slot.

Use the authored requirement to distinguish method binders from concrete
implementation or receiver binders. Retain the existing positional absence
through the prepared box, final resolution and LLVM vtable. Keep missing
implementation evidence an error for otherwise supported endpoints.

A direct call to a generic member through the box must reach a clear
implementation-limit diagnostic at the selected call site, before creating
or using a fixed-slot adapter. Keep overload selection and language
admissibility separate from this implementation limit. Preserve the existing
diagnostics for calls with hidden Self inputs and for static members.
Implicit opening and direct generic dispatch implementation are outside this
repair.

## Required controls

On a fixed carrier show that box-only and mixed generic/nongeneric inputs fail
at formation. The candidate must pass check, AOT and JIT, including both
nongeneric slots surrounding an unused method. Verify the reserved
unavailable slot and exact loaded targets. Exercise a direct generic call with
an inferable argument and one whose generic binder leaves the public signature
shape concrete. Both must be rejected as an implementation limit without
emitting a dispatch through an unavailable slot. Verify existing
unavailable-Self and retained witness controls with unchanged expected results.
Independent review must check the first source consumer and final vtable.

## Targeted validation and remaining boundary

The `ef3ef08a` generation-3 carrier (`4a539a0b31c6`) reproduced the
formation failure in check, LLVM AOT and ORC for both the unused generic
method and the mixed layout. The scratch V2 candidate accepted both. The
mixed AOT executable and ORC printed 41 and 42. LLVM retained the layout
`[copy, drop, fixed, null, other]` and used exact method indices 2 and 4.
Two direct calls returned the typed Limit through the CLI failure channel
in check, AOT and ORC. The candidate alone does not satisfy the issue.

Independent review and follow-up probes found that a selector-only candidate
with a wrong concrete argument type was diagnosed as Limit. Calls with a
missing `inout`, an unsatisfied requirement condition, or an incompatible
known result also reached the availability guard before source checking.
Keep the selected source status and validate arguments and applicable proof
obligations before requesting a fixed execution slot. Keep the formation
reader independent of an invocation. Confirm that omitted type arguments
on the concrete-signature control do not stand in for a fully checked
generic invocation. Source-call validation, including context and condition
handling, can reuse the authored requirement readers and ordinary written
argument checker.

The fixed physical signature control uses an inferable method argument:
`fn fixed[Value](token: Token[Value]) -> I64`, with `Token[Value]` storing
one `I64`. This keeps both guarantees in scope. The concrete-receiver calls
with `Token[I64]` and `Token[Bool]` compile on the fixed carrier. Generated
LLVM uses separate named struct types with the same `{ i64 }` storage and
the same argument passing and return conventions. The existential-receiver
variant still needs the source-checking and fixed-slot rejection guarantees
above. V2 rejects it with Limit, which alone does not prove valid selection.

A declaration with a binder absent from all source parameters and the result
(`fn fixed[Value]() -> I64`) can still be a formation control. Its `fixed()`
call has no type evidence for `Value`; the explicitly bound call belongs to
[com-nkn6](com-nkn6.md) with the explicit-call prerequisite
[com-uutc](com-uutc.md). No phase-three dependency on that feature is needed.
