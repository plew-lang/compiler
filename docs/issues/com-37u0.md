---
id: com-37u0
status: open
deps: []
links: [com-mmk9]
created: 2026-10-30T15:44:59Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Narrow default value and declaration mode inputs

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/ownership-pattern-default-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-ownership-pattern-default-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Guarantee and Scope
Exact APIs: checkFieldDefaultValue, checkParamDefaultValue, checkParamModes, checkAllParamModes; actual calls 4. Exactly per-entry api_input_profiles and conditional namedservices, not group-wide union. Tinyreadonly shape orpatternadapters do notinherit E/S/Q from neighboringwideentry.

Keep actual per-entry readonly owners and controlled writer services. Broad inout Comp exposes unrelated source loading/Syntax construction/arbitrary operation/body/signature/executable publication/final queues/config writers beyond each exact neededwriter set. Coherent readonlyowners/passivedescriptors justified; CompnotdirectnativeLlvmCtxowner. Keep per-entry source operation/default/guard/identity contract and all existing main C repair classifications and owners separate.

## Completion
Change actual listed API/delegate signatures and exactly all recorded sourceconsumers; no Comp/CompRef/rawmutable Arena/capture facade. Keep coherentreadonlyowners/passivearguments, ParamId/declaration/source/binding/body/proof/sessionidentity, defaults/orderedprefixes/diagnostics/trace and actualscopedwritersemantics. Distinguish currentlegacyerrorgaps fromfutureall-exit restoration. RelevantTDD/refactor structural/behavior checks and independentimplementation review areseparate futurework.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
ExistingmainC/unused/optional/J/O and otheroriginalscopes, source/language/solver/ownership/pattern/coverage algorithm certification, productexecute/GREEN/ABI/native/performance.

## Adopted Implementation Intake

`69ea4c729` retires `checkFieldDefaultValue` and `checkParamDefaultValue`
with their only callers. Default literal and value compatibility checking
now follow the generator's ordinary return and retain its authored slot.
The [com-yeua evidence](com-yeua.md#current-boundary) covers eager and
deferred demand, literal bounds, and raw and retained failure paths. The
`checkParamModes` and `checkAllParamModes` input-authority work remains open.

[com-yjyu](com-yjyu.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-acfl, met-ia09; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-defaults-and-literals.json) retains all main/mixed roles and normative grounds. Existing field/parameter default checking and declaration passing-mode validation are source-owner and callable-signature contracts. Keep per-entry writer profiles instead of importing neighboring checker authority.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.
