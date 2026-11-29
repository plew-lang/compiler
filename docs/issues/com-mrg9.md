---
id: com-mrg9
status: open
deps: []
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 3
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Specialize private call signatures for used arguments and fields

Use common physical signature descriptors and callee field-use facts for selected direct private callables. Cover both dropping entirely unused physical arguments and splitting aggregates into used fields. Keep natural source APIs and use the existing ABI on unproven paths.

Survey H. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Test forwarding, unused whole arguments and fields, ownership, evaluation and destruction timing, signatures and code size. Keep any observable evaluation and equivalent owner lifetime when physical transport is removed. Verify agreement for affected definitions, calls and adapters, including ORC where applicable. Establish the reduction beyond existing LLVM promotion. Record independent review before closure.
