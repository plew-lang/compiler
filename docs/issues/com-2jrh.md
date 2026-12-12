---
id: com-2jrh
status: closed
deps: []
links: []
created: 2026-10-13T01:03:13Z
type: task
priority: 4
assignee: Koji Murata
tags: [mid, ownership]
---
# Investigate sharing cleanup CFG paths

Optional sharing of generated cleanup paths. Distinct drop ownership states, flags, conditional access checks, and cleanup ordering must survive CFG sharing. Similar emitted instruction text does not prove equivalent obligations.

Design: [Pass contracts](../design/passes-and-optimization.md), [ownership and lifetimes](../design/ownership-and-access.md), and [verification](../design/verification.md).

Evidence scope: migrated from meta agents/optimization-candidates.md at meta revision ca56d9b6. These are retained investigation candidates, not newly reproduced defects or adopted implementations. Implementation requires renewed source inspection and applicable correctness/performance gates.

## Acceptance Criteria

Specify an equivalence condition and test conditional moves, flags, destruction order and exceptional/terminal exits applicable to the changed paths.

## Existing-Feature Conformance Classification

[com-604k](com-604k.md), scope record [com-esri](com-esri.md): **Outside: optional optimization**.

Cleanup CFG sharing is optional; each current exit must already perform the correct cleanup.

## Notes

**2026-12-12T19:23:44Z**

Closed in triage 2026-12-13: optional speculative optimization with no evidence of benefit (priority 4 requires justification). Reopen with a measurement that motivates it.
