---
id: com-e3we
status: open
deps: []
links: []
created: 2026-11-29T08:14:11Z
type: task
priority: 3
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Specialize existential calls with known concrete types

Consume saved concrete type, conformance and witness facts for known any values. Consider box elision only under proven lifetime, identity and mutation equivalence. Keep erased execution for unknown cases.

Survey L. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Cover differing witnesses, mutation and CoW snapshots, escape, cleanup and affected AOT/ORC entry points. Confirm the intended dispatch or box reduction and track specialization cost. Record independent review before closure.
