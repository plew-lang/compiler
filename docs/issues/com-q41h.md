---
id: com-q41h
status: closed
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

## Checked Assignment Plan

Lower is the producer. For one authored assignment it emits, in source
order, the saved receivers, keys and reference owners, one home per indexed
parent, the update, and the setters from the innermost parent outward. It
records the statement sequence, each setter's selected getter and saved key
occurrences, and the step that owns each generated getter.

Source verification is the publisher. It checks the sequence against the
block, verifies the whole destination once together with the RHS, and seals
each step: a physical store keeps its checked destination, RHS, term and
writable root, and a setter keeps its invocation, lexical call site and
writable root. The right operand of an update whose left operand is the
update's own getter comes from the authored operator record of the update's
value. An update's setter paired with its getter must be such an update, or
the plan is refused. A reference owner's scope is associated with its child plan.

Mid is the final consumer. It builds a preparation, store or setter only at
its planned position, checks each operand, key occurrence and root against
the sealed step, and evaluates a generated getter only inside the step that
owns it. The compound operator's authored right operand is built without the
left operand's getter authority. The scope's child plan owns exit on the
normal and early edges, so an early exit runs cleanup and skips the setters.

## Removed Competing Paths

- The recursive rebuild of an already evaluated base during writeback.
- Final access freezing by scanning every candidate; it uses the existing
  expression-to-candidate index.
- Separate decoder scheduling of evaluation; both decoders lower the place
  shape and share one assignment builder.
- The ordinary assignment table as a second source for a sealed store; its
  row transfers into the checked step.
- An authored setter, preparation binding or generated getter reached from
  an ordinary statement, the standalone binding builder or a call dependency
  outside its plan. Mid rejects each before evaluation.

Whole-element assignment keeps its setter-only path and invents no getter.
Reference access outside assignment is unchanged. New standard-reference
APIs stay with [met-op15](met-op15.md).

## Scenarios and Evidence

| Guarantee | Control | Evidence |
|---|---|---|
| One getter and one setter per update, final value, plain, compound and nested, linked AOT and ORC | `indexed_assignment_getter_writeback` and two visibility rejects | [writeback](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-getter-writeback-verification.json) |
| Saved key survives later mutation; reference receiver saved before a later key rebinds it | `indexed_assignment_saved_key`, evaluation-order fixtures | [order](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-assignment-evaluation-order.json), [homes](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-prepared-homes-verification.json) |
| Early exit evaluates the getter once, runs cleanup and calls no setter | early-exit controls in linked AOT and ORC | [setter origin](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-setter-origin-verification.json), [scope](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-assignment-scope-verification.json) |
| A replaced destination, key occurrence, selected setter, getter or source owner is rejected even when types agree | internal `mid_source_owner_admission` | [key](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-writeback-key-admission.json), [inputs](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-storage-inputs-verification.json), [calls](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-access-selected-calls.json), [field receiver](../../../evidence/rejection-domains/diagnostic-domain-implementation/field-projection-receiver-verification.json) |
| Reordered, duplicated, embedded or skipped setters and stores are rejected; setter-only assignment uses the same sequence | internal control | [setter admission](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-setter-admission-verification.json), [store plan](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-physical-store-plan-verification.json) |
| The writable root of each setter and store is the checked binding or reference evaluation | internal control | [setter root](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-setter-root-verification.json), [physical root](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-physical-root-verification.json) |
| RHS incompatibility and missing write permission keep their source diagnostics | check, AOT and ORC rejects | [RHS](../../../evidence/rejection-domains/diagnostic-domain-implementation/nested-assignment-rhs-verification.json) |
| A preparation runs only at its checked position; a generated getter runs only in its owning step, and not in the compound RHS; an update that lost its own getter is refused by source verification | internal control, four RED cases on the previous sources | [preparation](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-preparation-admission-verification.json), [getter owner](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-getter-owner-verification.json) |

The original inputs and traces are in the
[investigation record](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-compatibility-investigation.json).

## Performance

The plan adds no traversal. Binding walks the getters generated by one
assignment; Mid compares one owner on existing candidate lookups; ordinary
let recording does one sparse lookup when an assignment input exists. Formal
self-host medians inside this range are 8.442357 s (`02729111a`) and
8.451412 s (`3a0a9d112`), after 8.285801 s (`fcf526b9d`) before it. The
[separation](../../../evidence/rejection-domains/diagnostic-domain-implementation/indexed-writeback-self-host.json) attributes that increase
to added input and to run conditions whose environmental cause was not
determined. Later slices compared equal on the same
source in development builds. The final candidate's formal measurement belongs to the
phase gate [com-p5um](com-p5um.md).

## Independent Review and Closure

Closed as resolved at compiler `4b1596d74`.

The completion review covered compiler `227d161d0^..df7e996d3` against the
access contract in [ownership and access](../design/ownership-and-access.md).
It found no contract violation in the code and ran its own ORC probes for
self-referential compound updates, nested blocks, `try` and `return` exits,
and global receivers. The re-review covered `df7e996d3..74918c7e7`. It
confirmed that the derived right operand equals the previous Lower rule for
every plan Lower produces, and found the one remaining silent case below.
The final check covered `74918c7e7..4b1596d74` and this record. It found no
contract violation and no valid plan that the new refusal rejects.

| Finding | Disposition |
|---|---|
| The issue body kept stale open-work statements and an accumulated history | Fixed: this body states the current contract; history stays in Git |
| Mid trusted a Lower-supplied right-operand ID that source verification only copied | Fixed in `74918c7e7`: source verification derives it from the authored operator record; Lower no longer supplies it |
| The derivation returned zero, not a refusal, when a paired update's left operand was no longer its own getter | Fixed in `4b1596d74`: source verification refuses that plan. RED on `74918c7e7`, where the tampered update passed verification |
| Suspension of the getter grant in nested ordinary blocks has no isolating RED control | Kept as scope discipline: a block restores the enclosing step's state after nested statements. A valid plan reaches a block from a step in the RHS of the update and in a key binding. The compound RHS is already excluded, and a plain update or key binding owns no getter. No tampered plan that isolates the suspension from those checks was constructed |
| The getter owner is set after registration over a suffix range | Not adopted: both decoders lower the key and RHS before the range opens, the range is closed at each generation point, and a second owner panics |
| The timing sample in the getter-owner evidence predates that slice | Fixed in the evidence note; the slice's judgment is structural |
| The refusal shares its message with the sibling sequence checks, so the control cannot tell them apart by text | Not adopted: these are one internal refusal of a malformed sequence. The control's RED on `74918c7e7` and the single changed function isolate the new check. It reaches the operator-record mismatch branch; the owner and pairing branches need a tampered Lower record |

The normal suite on `df7e996d3` kept the previous 214 failures with no new
failure or changed kind:
[comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/normal-after-getter-owner.json). The two later source
changes have their build and the focused AOT, check and ORC controls in the
[getter-owner record](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-getter-owner-verification.json).

Not covered here: the whole normal suite after `df7e996d3`, ASan/LSan,
bootstrap and formal performance on the final candidate. Those belong to
[com-p5um](com-p5um.md) and [com-9l3b](com-9l3b.md).
