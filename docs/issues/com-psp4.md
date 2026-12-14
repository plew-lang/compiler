---
id: com-psp4
status: open
deps: []
links: []
created: 2026-12-14T00:13:36Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, frontend, verification]
---
# Move the representation mapping integrity control from a run fixture to an internal harness


## Problem

`tests/fixtures/run/function_unit_result_mapping_integrity.pw` fails with
"panic: invalid representation mapping admitted" since `b90fe4103` (com-30u1,
sealed signature admission); it passed at `a675522ce`. The fixture imports the
compiler through `use /Frontend` and corrupts a representation mapping to
check that the validator refuses it. After the sealing its first scenario
passes without the validator running and its second gets the no-op `Ok`: a run
fixture is compiled in place and cannot reach the private phase, and no public
entry leaves admission open. The expectation is stale; the compiler is not
wrong.

com-lcu9 found it while repairing the same staleness in internal harnesses and
left it, because the fixture suite is outside that inventory.

## Guarantee and Scope

The control runs where it can reach the phase it tests: as an internal harness
of the owning module (`owner: "Frontend"` in
`tests/compiler/internal-harnesses.json`). The scratch probe of the inventory
(`FunctionUnitResultMappingIntegrityMain.pw`, stdout `1`) passed in that form.
The run fixture and its golden are removed in the same change.

## Excluded

The validator and the sealing of signature admission (com-30u1), which stay as
they are; other run fixtures that import the compiler.

## Completion

The harness is declared and passes; a control that disables the validator makes
it fail; the fixture is gone from `tests/fixtures/run`; `./validate test` shows
one failure fewer; independent review.
