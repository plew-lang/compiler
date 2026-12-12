---
id: com-2alm
status: open
deps: []
links: [com-0mwd]
created: 2026-11-29T08:14:10Z
type: task
priority: 2
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Forward Mid destinations and eliminate redundant aggregate temporaries

Start with local storage-to-storage forwarding and destination fusion. Cover field-wise decomposition of aggregate temporaries, dead field stores and redundant loads. For any case covered by the existing LLVM pipeline, record evidence of equivalent elimination and retain that owner. Reuse def/use and alias facts when scope overlaps with com-zowv. Existing explicit destinations remain the starting point.

Includes constructing directly into a function's result storage (from closed com-0mwd): prove alias and lifetime constraints first, keep the logical ReturnBoundary and source-site provenance, and do not change destruction order.

Survey I. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Preserve aliasing, initialization, load snapshot, return provenance and cleanup order. Compare enabled/disabled behavior and confirm the intended temporary, transfer or load disappears. Record independent review before closure.
