---
id: com-fatn
status: open
deps: []
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [verification]
---
# Freeze and reconcile the pre-removal baseline

Reconcile `20261203T234343-test-fe087c` (258 failures, inputs unchanged) against `20261203T101926-test-b6bc0d` (265 failures). Use case identities and diagnostic/failure reasons, not failure totals. Preserve exact source, Syntax, fixture, carrier, and result IDs and links. Keep the existing com-fd9p/com-wqb7 certification separate from this baseline.

## Acceptance Criteria

Review and save the case-level comparison with a pinned runnable pre-removal carrier. Explain any new or changed failure and preserve or assign its existing owner. Capture the baseline and crossing-feature scope for expected removal deltas.
