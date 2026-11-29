---
id: com-ycbn
status: open
deps: [com-g9dp]
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 3
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Hoist redundant Array uniqueness checks out of loops

Use the CoW mutation and invalidation facts to move or consolidate uniqueness checks for a stable buffer within loops.

Survey F. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Cover zero iterations, early exits, buffer replacement, reallocation, sharing, callbacks and invalidating calls. Preserve check/failure timing and show a structural reduction on safe loops. Record independent review before closure.
