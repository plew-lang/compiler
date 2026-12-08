---
id: com-100o
status: open
deps: []
links: [com-mmk9]
created: 2026-10-30T13:48:03Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Narrow arithmetic and empty match type query inputs

[com-1fq7](com-1fq7.md) moves the empty-match coverage decision into the
shared coverage query. The match-specific type query formerly in
`checkEmptyMatchSubject` survives as the subject-type obligation in
`verifyMatchCoverage`. Narrow that query alongside `arithIntType` and
leave the shared coverage decision with its existing owner.

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/arithmetic-empty-match-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-arithmetic-empty-match-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Guarantee and Scope
Exact arithIntType/checkEmptyMatchSubject APIs and3actual product calls, no fixtures. Both original families stay complete under one owner.

Use bounded coherent type-query owner interface with legitimate current source/session/environment/cache and actual query writer effects; no unrelated Comp authority through closure/facade. Preserve lhs shortcircuit; nonempty match still type queries; cold/warm fresh literal-context lookup; exact nominal enum identity and0variant check, same diagnostics and lifetime. Readonly integer source classifier separate from canonical/name/lateBare enum adapter. See pinned per-entry/query contracts.

## Completion
Change real signatures and all3actual callers, remove broad/captured authority; cover positive/reject/boundary/noninterference/query-error/default/coldwarm/instance and source literal-context controls, all-exit temporary scope restoration distinct from valid persistent effects, independent structure/gates. No generic algorithm/source acceptance change.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
Other original scope/J/C/O/optional and query producer correctness redesign; product execution/performance/GREEN within source audit.



## Adopted Implementation Intake

[com-vr57](com-vr57.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): com-fuo8, met-6e6k; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-frontend-services.json) retains all main/mixed roles and normative grounds. Arithmetic term and empty-enum match subject queries are existing source type/completion boundaries. Preserve lhs short-circuit, nonempty-match type queries, literal context, nominal enum identity and errors while narrowing the actual query owner.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.
