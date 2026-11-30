---
id: com-yexk
status: open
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
