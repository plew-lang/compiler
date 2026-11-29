---
id: com-3usn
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
# Stack-allocate nonescaping closure environments and capture cells

Start with synchronous captured environments whose uses are known. Extend to shared capture cells only with proof that their identity and lifetime are preserved.

Survey J. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Test escaping, shared mutation, indirect callbacks and suspend/frame lifetimes as counterexamples. Preserve cleanup on all exits. Confirm removed heap allocations and use focused sanitizer coverage. Record independent review before closure.
