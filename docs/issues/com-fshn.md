---
id: com-fshn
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
# Specialize calls for known closure values and captured constants

Use selected callable identity and stable capture facts, beginning with a bounded direct private call pattern. Limit code growth and preserve canonical callable/publication behavior.

Survey K. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Test distinct closure instances, shared mutable captures, escape and unknown targets. Confirm the intended call, environment or copy reduction without duplicate evaluation. Measure extra specialization and emitted code. Record independent review before closure.
