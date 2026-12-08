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
