---
id: com-385s
status: in_progress
deps: [com-nutc]
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [verification]
---
# Validate removal and reconcile affected stage-three tickets

On the pinned combined removal candidate, classify fixture and test-result changes against the saved baseline by case and reason. Run the applicable normal, generation, dependency, ASan/LSan, fixed-point and formal performance checks under the [validation criteria](../../../agents/validation.md). Cover AOT, ORC, and bootstrap/dependency paths. This validates the removal increment against its baseline. [Stage-three final gates and integration](met-si6j.md) remain separate.

Verify that the pinned old seed builds the new sources and separately verify the fixed point between new generations. The tracked old seed comparison is expected to report stale once the output changes. If testing reseed/bootstrap consistency, use an isolated checkout and candidate seed. Preserve the current checkout's dependency override, executable, and adopted seed.

## Acceptance Criteria

No unexplained failures or weakened assertions. Reconcile prior audit and implementation issues, including the inherited-receiver contract and completion table in [met-ia09](met-ia09.md#inherited-receiver-boundary). Preserve the existing com-v2xk evidence and any open ordinary clause identity, method alpha map, selected witness, or Mid obligations. Record the evidence that lets the epic close feature-only tickets after this task, and retain uncovered ordinary behavior in mixed tickets.

## Verification inputs

Use the [frozen pre-removal baseline](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-removal-baseline.json), [fixture mappings](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-fixture-inventory.json), and [linked consumer checks](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-consumer-removal.json). Compare full test outcomes and reasons after applying the mappings. Check current ordinary obligations in mixed tickets against the remaining API and fixture names. Audit-time receipts continue to refer to the revisions they observed.
