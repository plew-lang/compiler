---
id: com-9ovy
status: open
deps: []
links: [com-mmk9, com-isam]
created: 2026-10-29T18:26:07Z
type: task
priority: 2
assignee: Koji Murata
tags: [frontend, verification]
---
# Narrow structural newtype and existential metadata inputs

Evidence: [capability decision](../../../evidence/compiler-api-audit/capabilities/lowering-and-structural-leaf-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-capability-lowering-and-structural-leaf-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This finite follow-up is independent of audit closure; implementation admission is assigned below; no product repair was performed by the audit.

## Guarantee and Scope
Exact confirmed structural queries and existentialSelfTerm only; retain semantic identity/byte fallback/ParamId/newtype/associated binding semantics and actual interner/type append effects. Complex normalization/admission is excluded.

Exact affected API subsets and preserved required data are owned by the linked decision rows:
- codegen-newtype-structural-boundary-and-witness-receiver-queries: newtypeBoundaryTypesCompatible/selectedWitnessReceiver
- codegen-existential-structural-query-and-binding-output: Structural ParamId/compatible existential/binding output helpers in exact family
- codegen-existential-self-term-and-dispatchability-construction: existentialSelfTerm only; dispatchability remains unresolved component

## Actions and Completion
Narrow the actual APIs and all actual source/fixture consumers, preserving required data/effects and removing competing broad signatures.

For an unresolved input question, first produce an exact direct/delegated reader/writer, identity, error and caller map for this finite scope and independently review the resulting justified/excess/unresolved disposition; assign finite repairs if necessary. For a confirmed narrowing, apply task-start TDD/refactor rules, preserve behavior with relevant controls, change real signatures and final consumers, and prove full unrelated authority is not retained through a wrapper/capture. Preserve cache/interner effects, source/session/owner lineage, diagnostics, restoration, lifetime and ordering. Readonly grants are not mutable grants. Enumerate actual callers rather than assuming representative examples or helper counts equal all call expressions. Review independently and run gates appropriate to the eventual change. Investigation completion must not claim repair/GREEN.

## Excluded
Other APIs, changed source acceptance/algorithms/ABI, unsupported feature work, product repair/execution/performance within this audit.
Optional components stay optional and must not become mandatory merely because they share a row. No changes to language acceptance are delegated by this issue.


## Adopted Implementation Intake

[com-ptko](com-ptko.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-6e6k, met-ia09; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-mid-and-lowering.json) retains all main/mixed roles and normative grounds. Existing newtype/existential structural and witness-receiver queries consume exact nominal, ParamId and associated bindings. Narrow their actual structural/interner authority while retaining current declaration identity and explicit evidence, without expanding normalization/admission.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.
