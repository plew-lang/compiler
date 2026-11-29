---
id: com-g9dp
status: open
deps: [com-0dx6]
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 3
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Propagate Array buffer uniqueness across mutation intervals

Expose buffer identity, uniqueness and invalidation at a shared Mid/runtime boundary. Use the shared mutation interval contract decided by com-0dx6 for indexed projections and other Array mutations and preserve the distinction between ownership of a value and uniqueness of its backing buffer.

Survey E. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Remove only redundant uniqueness checks using established facts. Test alias creation, escape, reallocating mutations, retained snapshots, unknown effects and joins. Show fewer runtime checks and equivalent results. Record independent review before closure.
