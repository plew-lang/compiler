---
id: com-n208
status: open
deps: [com-zowv]
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 3
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Sink ownership copies across Mid control-flow joins

Extend the def/use and lifetime facts from com-zowv to relocate or coalesce copies across proven CFG edges.

Survey C. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Test diamond and loop paths, path-specific and repeated consumption, critical edges and early cleanup. Confirm fewer copies on the intended paths and equivalent owner lifetimes. Record independent review before closure.
