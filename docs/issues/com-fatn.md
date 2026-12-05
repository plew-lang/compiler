---
id: com-fatn
status: closed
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

## Baseline outcome

[Reconciliation and pinned inputs](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-removal-baseline.json) cover 3,352 common cases and four added passing controls. Eight earlier failures pass, one earlier pass fails, and the 257 shared failures retain their categories and normalized diagnostic text. Both inputs were unchanged. Ordinary `source_derived_assumption_evidence` is the additional failure and remains with [com-fd9p](com-fd9p.md), which changed the implementation-clause validation route. The AOT fixture aborts on a changed rejection diagnostic for ordinary function-scope evidence. Its source and expected output are unchanged.

The candidate `6973b554c` retains the generation-2 fixed-point carrier with SHA-256 `f618dcaef0e434a14d829d40c06424054248d24ccd7c52547b4769f7e02f4cef` at `compiler/bin/carriers/f618dcaef0e4/plewc`. Its adjacent std hashes match the suite inputs, and a fresh check importing `@Std/Io` succeeded. The baseline preserves failures for comparison. It does not close the two prior repair tickets or certify the entire suite.

Independent review re-extracted and matched the case receipts and all recorded diagnostics, verified the revision trees and carrier/Std files, and confirmed the existing owner of the additional failure.
