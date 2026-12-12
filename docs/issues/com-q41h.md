---
id: com-q41h
status: in_progress
deps: []
links: []
created: 2026-12-08T16:53:54Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-yeua
tags: [frontend, mid, ownership]
---
# Reuse each selected getter during indexed assignment writeback

Nested indexed assignment evaluates an outer custom getter twice. Compound assignment to the same field evaluates it three times before the one setter. The getter is observable. This shares the assignment-place authority and writeback chain tracked in com-yeua.

## Reproduction

The candidate at `0bd2b9b75` prints `get row` twice for
`shelf[0U64][1U64].n = 9I64` and three times for the corresponding
`+= 9I64`. Both modes print `set row` once. The final values are 9 and 11.
The expected trace has one getter and one setter in both cases.
[Inputs and AOT/ORC traces](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-compatibility-investigation.json).

## Design

Represent each storage step and its evaluation dependencies once. Reuse existing AccessCandidate selection and frozen Access inputs where applicable. The authored assignment must pass the chosen getters and setters to Mid; a recursive rebuild of an already evaluated base is a competing execution path.

## Acceptance Criteria

Use the recorded custom getter inputs as RED. Confirm exactly one outer getter and one outer setter per update, the expected final value, and the saved key under later mutation in linked AOT and ORC. Cover plain and compound writes, nested steps, an ordinary whole-element setter with no getter, and unchanged reference access. Verify source selections through final Mid consumption, remove duplicate reads, and obtain independent review. Keep new standard-reference APIs outside this task.

## Verification and Remaining Work

Compiler revision `227d161d0` evaluates each indexed parent once, uses
the saved result in the update and reverse writeback, and pins an evaluated
reference owner through the assignment. The inserted scope releases the pin
before the next statement or during an early exit. The visibility checks still
apply to every writeback field.

Linked AOT and ORC match the expected output for the three new run fixtures.
Both visibility fixtures fail with a Source diagnostic in check, AOT, and ORC.
The 45 related mode checks and the native frontend harness passed. Independent
review accepted this runtime repair.
[Verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-getter-writeback-verification.json).

The shared Access plan from source selection through the final Mid consumer
and validation of the final candidate remain open. Ordinary assignment still
passes separate selected calls for its getters and setters.

Final access freezing now uses the existing expression-to-candidate index.
Both registrations (the getter and its place expression) retain the original
first-match behavior. Seven fixtures covering nested inout access and
assignment passed in check, linked AOT, and ORC before and after this change.
The next handoff needs to preserve the authored assignment's outer storage
and selected write steps together. The generated mutable local describes the
execution of one step and supplies no permission for the original storage.
Share the frozen inputs with call-owned Access; keep the assignment occurrence
and the call operand as different consumers of those inputs.

The existing Mid call marker takes its identity from a call terminator and
the verifier uses that terminator's inout operands to prove delegated
writeback. An assignment does not have that parent. It evaluates its RHS
before the normal writeback and may leave through `try` or `return` instead.
Reuse the selected getter/setter and evaluated-place facts across both
consumers. For an assignment, retain the original write permission and the
normal writeback continuation from the authored statement. Never invent an
inout call or infer delegation from a nearby setter.

Exercise two same-typed destinations and two evaluations of the same key
expression. A Mid consumer must reject a plan with a replaced destination,
key occurrence, selected setter, or source owner even when types agree.
Keep the early-exit control alongside the plain, compound and setter-only
controls. Verify that an early exit runs cleanup and skips the setters.

Revision `0079b58e9` passed the private checks for authored setters in both
decoders, the Raw/Source control, and the linked AOT and ORC early-exit
control. The latter evaluates the outer getter once, returns the error,
and leaves the original value intact without calling the setter.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-setter-origin-verification.json).

Generated setters for read-modify-write now retain the actual getter from
the existing AccessCandidate index. Source rejection can check that both
operations use the same receiver and saved key. Replacing the getter makes
the writeback receipt invalid in both decoders. Whole-element replacement
retains its setter-only path. This is source provenance for each pair.
Admission of the full destination and consumption of the shared plan in Mid
remain open.

Nested setters also retain the primary update's statement identity. A
physical store must keep its original target and RHS. When the primary
update is itself an indexed setter, its selected occurrence must still
match the original receiver, evaluated key, and value. Each writeback
therefore belongs to a specific update as well as a specific getter.
Do not derive write permission from that structural identity. Source
checking still has to admit the whole destination and pass the selected
operations to Mid.

For each physical assignment, source verification now publishes the
destination, RHS and checked destination term in the owning body's facts.
Mid uses that term for the storage boundary and rejects a changed operand,
even when the replacement expression was independently checked at the same
type. This establishes the checked input for each physical store in a
writeback sequence. The encompassing plan still has to carry the selected
indexed operations and the outer storage permission together.

The source block verifier publishes each nested assignment's checked stores
in order, after checking the whole block. Mid consumes those stored statement
and setter identities and rejects a changed writeback order, including a
swap of two individually valid setters. The plan shares the existing
per-store operand and call facts.

RHS compatibility now retains the completed destination check for the
authored assignment. An incompatible Unit RHS with a writable outer root
produces a Source type diagnostic. An immutable outer root produces the
existing write-permission diagnostic in concrete and generic bodies.
Source checking verifies each remaining writeback operation once and stops
at the end of that assignment. The owner proof becomes invalid when a
writeback step is replaced or reordered.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/nested-assignment-rhs-verification.json).

Mid now consumes the assignment's checked setter receipt. Keeping a setter
expression ID and replacing its saved key with a different occurrence of the
same type invalidates the receipt. The source diagnostic and the Mid check
share the invocation comparison.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-writeback-key-admission.json).

The checked setter also carries its lexical call-site key. Mid uses
that identity for the writeback call and passes the selected template
through evaluation. Finalization of call-owned access retrieves both
accessor facets through the existing body-and-call-site resolution index.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-access-selected-calls.json).

Lower now publishes the receiver/key evaluation occurrences in one indexed
storage input record. The assignment setter receipt uses the same input
shape and pairs its getter by those occurrences. Mid checks the getter's
operands before use, including before the direct Array read. Call-owned
Access uses the same record to prepare the key and freeze the input recipe.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-storage-inputs-verification.json).

The saved assignment bindings now carry their exact evaluation occurrence
through source admission into Mid locals. They use the same local identity
field as call-owned Access. A lexical binding is found through its binding
origin; the call's prepared local range admits only its anonymous homes.
This keeps an assignment evaluated inside an inout key from becoming an
input of the enclosing call. Mid rejects a substituted initializer and
checks that subsequent passes preserve the saved identity.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-prepared-homes-verification.json).

The decoders now lower the place shape and leave evaluation scheduling to
the shared assignment builder. A reference receiver is saved before a
later key can rebind it. Ordinary, compound and whole-element assignment
agree with inout on the selected cell. The checked statement sequence
covers preparation and writeback, and Mid rejects exchanging two admitted
preparation bindings even when their initializers remain unchanged.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-assignment-evaluation-order.json).

Complete the shared Access handoff of the original write permission,
evaluated root and inputs, selected operations, and continuation.
The reference-pin scope now has one checked association between its parent
statement position and child assignment plan. Mid enters the child using
that association and checks it at the child entry, including when an
ordinary block path would otherwise enter the same child. It rejects
reordering, replacement, duplication and omission within the executable
prefix. The child still owns scope exit on the normal and early edges.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-assignment-scope-verification.json).
Independent re-review accepted this scope boundary. It found that the
original writable root is still established by individual stores and
setters. Mid still needs a single assignment access fact that ties that
root to the prepared homes, accessor selections and normal continuation.

Field selection now retains the receiver's evaluation occurrence alongside
the selected physical slot. Mid and Access recipe construction refuse a
different receiver even when it has the same type. The internal controls
exercise a reference used by a generated setter and an indexed field passed
to an inout call. The development build and 17 focused AOT fixtures passed,
with 11 of those also passing check and ORC. Independent re-review accepted
the field receiver handoff. This increment leaves the shared assignment
Access plan open.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/field-projection-receiver-verification.json).

Setter-only source assignments now enter the same checked assignment
sequence as read-modify-write. Mid executes an authored setter only through
the checked step and rejects an unvisited assignment position inside the
source executable prefix. The regression exercises reordered, duplicated,
embedded, and skipped setters and restores both original assignments.
Independent re-review accepted this boundary. The same-source development
comparison found no reproducible regression across three alternating pairs.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-setter-admission-verification.json).

After successful source verification, a physical store's checked destination,
RHS and term transfer from the ordinary assignment table into its checked
writeback step. Mid consumes that step only at its planned position.
The internal control materializes the original preparation, rejects the
detached store, then accepts the complete original sequence. RHS refusal
still uses the pending structure and agrees with the existing diagnostics.
Independent review accepted this transfer. The warmed same-source
comparison had equal medians and identical LLVM in all six pairs.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-physical-store-plan-verification.json).

The setter receiver's mutability check now supplies the binding declaration
or the reference owner evaluation to the checked writeback step. Mid
checks the actual receiver place against that authority. It rejects an
unrelated same-typed binding or reference cell, and preserves the reference
evaluation identity on the home used by the setter. Distinct evaluation
roles keep an inner assignment's reference home outside the ownership
requirements of an enclosing call's access inputs.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-setter-root-verification.json).

Physical stores in the plan now carry the same writable-root evidence as
setters. The source verifier records it with the checked operands. Mid
checks the resulting place through the shared root matcher, including the
evaluation identity of the pinned reference. A field projection cannot
become a whole-cell write. The internal control compares the plan's
published owner against the original field receiver and separately checks
rejection of the changed projection and success of the restored plan.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-physical-root-verification.json).

Performance follow-up for this slice is the new sparse lookup on ordinary
let recording when an assignment input exists. The Mid checks extend
existing local loops. No timing regression was established by this review.

Mid now admits generated preparation bindings only at their checked
assignment positions. Repeating the same preparation statement in an
ordinary position or passing it to the standalone binding builder is
rejected before its initializer runs. The Lower entry point requires the
plan's start position, so every generated preparation belongs to a plan.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-preparation-admission-verification.json).

Each access candidate that Lower generates for an assignment evaluation now
records the checked preparation or update that owns it. Mid admits the getter
only while it builds that step, on both the direct value path and through
prior call dependencies. Ordinary reads in a key or RHS remain available.
In a compound update, the selected operator's authored right operand is
built without the left operand's getter authority, and nested ordinary blocks
suspend it. The internal control substitutes the prepared getter into an
ordinary binding, and the update getter into a cast in an RHS condition and
in an RHS call argument. Each substitution is rejected before evaluation,
and each restored original builds.
[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-getter-owner-verification.json).
