---
id: com-zowv
status: open
deps: [com-wqd7]
links: []
created: 2026-10-13T01:03:13Z
type: task
priority: 2
assignee: Koji Murata
tags: [mid, ownership]
---
# Implement ownership-aware CFG copy propagation

Implement a bounded CFG propagation pass on admitted ownership IR, starting with forwarding through known definitions and extending across joins only where lifetime and ownership are preserved. Prove definitions for each use, alias/snapshot preservation, and destruction timing. Equality of type names, layouts, or drop implementations is not semantic type equality. Dominance alone does not justify repeatedly consuming a value defined outside a loop: each consuming execution needs a fresh definition. Propagating a source place must account for intervening writes, borrows, captures and aliases.

Design: [Pass contracts](../design/passes-and-optimization.md), [ownership and lifetimes](../design/ownership-and-access.md), and [verification](../design/verification.md).

Evidence scope: migrated from meta agents/optimization-candidates.md at meta revision ca56d9b6. That inventory recorded candidate mechanisms. Current implementation scope is defined below. Implementation requires renewed source inspection and applicable correctness/performance gates.

## Acceptance Criteria

Establish a bounded legal subset with enabled/disabled behavior comparisons, malformed-input controls, structural effect checks, and analysis/snapshot cost measurements. Preserve complete-expression temporaries, named binding ends, guaranteed by-value ownership, and ReturnBoundary provenance.

## Existing-Feature Conformance Classification

[com-604k](com-604k.md), scope record [com-esri](com-esri.md): **Outside: optional optimization**.

General CFG copy propagation is optional. Correctness of transformations already enabled is included under Mid/ownership verification.

## Adoption scope

The [copy suppression plan](com-9rt3.md) adopts this work as survey B. Establish reusable def/use and lifetime facts over the current Mid CFG. The current return-transfer eligibility investigation is [com-wqd7](com-wqd7.md). Cover distinct definitions, loop re-consumption, alias writes and independent cleanup. Demonstrate removal of redundant copy or destroy operations in the executable preparation path.
