---
id: met-wnan
status: closed
deps: []
links: []
created: 2026-11-29T03:23:38Z
type: task
priority: 2
assignee: Koji Murata
tags: [mid, ownership, performance]
---
# Compare Swift copy suppression with current Plew optimization coverage


## Investigation contract

Compare implemented Swift copy/ARC/CoW suppression mechanisms with current Plew product5e60542f, distinguishing released implementation, current-main implementation, proposals, partial Plew coverage and downstream LLVM-only effects. Cover indexed mutation/accessors, ownership copy propagation/ARC, value/address/aggregate transport and memory promotion, call/closure/existential specialization and enabling analyses. No product edits or promise of a speedup; no adoption of Swift source lifetime semantics by analogy.

Deliver a single evidence-backed report with primary-source links/revision, Plew actual producer/pass/backend paths, missing or limited mechanisms, applicability/safety conditions and priority hypotheses. A missing feature claim cannot be based on name-search alone. Identify already implemented guaranteed-indirect value transport, local copy-to-move and stable-read borrowing explicitly. Review the report independently and preserve references without resuming the stopped Access implementation. No runtime benchmark or full tests required for source-only investigation.

## Result and verification

[Survey](../../../evidence/swift-copy-optimization-survey/README.md) inventories12 related mechanism groups with partial/absent coverage, existing ABI/borrow/local-copy controls and applicability exclusions. [sources](../../../evidence/swift-copy-optimization-survey/sources.json) pins Swift6.2 release1ff1cc1/main74ac303 and hashes40 Swift/17 Plew source/design files. This is not a universal inventory of every Swift transform or a negative claim about all LLVM output. No product edits or self-compile timing were performed.

[Hand-written Swift probe](../../../evidence/swift-copy-optimization-survey/probe.json), Apple Swift6.2.3, confirms Array.modify/begin_apply/field-address/end_apply in SILGen and COW mutation markers under -O. It uses mutable fields and is not evidence of optimized immutable-field mutation or performance magnitude.

Independent swift_copy_inventory_review confirmed source hashes, actual pipeline/source and probe paths, and found no required gap. Incorporated clarifications: ARCSequenceOpts targets post-ownership SIL; native/ObjC array properties are not Plew missing features; CopyForwarding6.2 is address-only-centered, with no implied equivalent dynamic metadata burden in Plew; normal stable homes already forward ordinary arguments, while incoming-inout extra read borrowing is receiver-limited. Explicit source ownership modifiers are distinguished from optimization passes.

Outcome: investigated. Optional improvement candidates are reported, not adopted or blanket repair tasks. Access follow-up remains met-5e48; existing ABI integration com-ffar remains acknowledged. The stopped Access implementation and blocked7s goal were not resumed by this source-only investigation.
