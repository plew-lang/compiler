---
id: com-rv02
status: open
deps: []
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 2
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Replace eligible Mid copies with bounded read borrows

Use existing home and ownership facts for synchronous read-only uses. Cover ordinary arguments from stable incoming storage and bounded local copy lifetimes. Use com-nkoa for any broader effect-summary work actually needed.

Survey A. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Show copy removal with owner live and storage unchanged throughout every use. Test writes, aliasing, consuming uses, escaping and await as fallback controls. Preserve evaluation snapshots and use existing guaranteed-indirect ABI. Measure analysis and copy cost. Record independent review before closure.
