---
id: com-wjky
status: open
deps: []
links: [com-mmk9]
created: 2026-10-30T15:24:18Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Narrow lexical declaration name query inputs

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/lookup-lexical-adapters-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-lookup-lexical-adapters-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Current API Resumption Map

The endpoint names and call counts in the original audit below describe its
frozen source, not instructions to recreate removed APIs. Removal commits:
`2da08785`. Current same-path entries: `anonymousConstructionCandidates` in [Codegen/Resolve/Global.pw](../../src/Codegen/Resolve/Global.pw).
`typeHasAssocFn` and `typeHasAssocVal` use `realTypeNameInModule` for ordinary associated receiver classification. Actual candidate lookup still goes through the selected declaration reader such as `findAssocWithOrigin`. The constructor heuristic and `checkedAssociatedReceiverName` are retired. Existing semantic repair owner: [com-0n6g](com-0n6g.md).

Apply this task's original per-entry authority/lifetime guarantees to the
surviving path and its actual callers. Retain the existing audit evidence as the
baseline; reconcile which grants still need narrowing versus those eliminated
by the semantic repair. Deleted names alone do not prove the whole family fixed.
The task remains open until that finite reconciliation and required controls /
independent review establish closure; do not widen it to every API of the repair
owner or restore a superseded decision path.

## Guarantee and Scope
Audit-time APIs (9665094d): resolvedImplTraitBind, resolvedSyntaxImplTraitBind, traitOwnerAtUse, providedCopyTypeParams, globalIndexAtUse, namespaceModuleAt, newtypeUnderRef, newtypeUnderName, anonymousConstructionCandidates, constructionHasAnonymousFactories; actual calls 39. Per-entry api_input_profiles and controlled named services; group union never grants a small entry the wide query or frame effects of another. Coherent readonly pools/passive descriptors retained.

Keep actual per-entry readonly owners and controlled writer services. Mutable inout Comp exposes unrelated source/Syntax construction/preparation, body/executable registration, source body recording/inference cache, instantiation/worklist/configuration authority beyond each entry actual required controlled services. Not a claim Comp owns LlvmCtx native handles. Keep per-entry source operation/default/guard/identity contract and all existing main C repair classifications and owners separate.

## Completion

The audit inventory above includes `newtypeUnderRef` and `newtypeUnderName`.
[com-isam](com-isam.md) retires those readers. Enumerate the current callers
of the ordinary declaration, global, namespace and factory queries.
Change real listed signatures and exactly their recorded actual source/fixture consumers plus necessary limited readers/writers/unifier/query/frame boundaries. No Comp/CompRef/raw mutable owner/capture facade. Preserve source/module/selected declaration/ParamId/view/proof identity, defaults, ordering, pending Local/interner/type/memo/evidence/layout prefixes, diagnostics/sentinels, same-session lifetime and future all-exit temporary restore. Appropriate structural/behavior TDD and independent product review are separate future work.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
Other original main C/J/O/optional/components and existing repair owners; algorithm correctness/solver/termination/GREEN/performance; unrelated source/body/executable/configuration writers.

## Adopted Implementation Intake

[com-ptko](com-ptko.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-ucze, met-ia09; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-mid-and-lowering.json) retains all main/mixed roles and normative grounds. Current lexical implementation/global/namespace/anonymous construction queries participate in source candidate and binder resolution. Preserve visibility, exact declaration/Self/ParamId identity and actual conditional interner/query services without whole compiler or executable authority.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.
