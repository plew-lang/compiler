---
id: com-0dx6
status: open
deps: []
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 1
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Design and prove direct indexed mutation in Access

Compare an internal mutation-access representation with an equivalence rewrite of selected get/modify/set. Scope the first implementation to admitted standard Array indexing and nested physical fields using exact callable identity. Access owns the decision and emits a verified interval for backend consumption.

Survey G. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Document the compile-time proof of unique backing, nonoverlap, storage and owner stability and absence of invalidating reentry. Preserve key evaluation, bounds, getter/setter effects, reverse writeback and cleanup, including early exit. For nested CoW storage, distinguish outer-to-inner uniqueness preparation from reverse writeback. Include snapshot controls and preserve commit-before-release where replacement can trigger destruction. Identify fallbacks for snapshots, custom accessors and unknown effects. Give met-5e48 concrete eligibility and test controls. Synchronize design if the selected representation changes its contract. Public accessor syntax is outside this task. Record independent review before closure.
