---
id: com-bvfx
status: open
deps: []
links: [com-mmk9]
created: 2026-10-30T13:07:46Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Narrow field, selected method and cast verification inputs

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/verification-ops-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-verification-ops-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Guarantee and Scope
Exact APIs: verifyFieldReadVis, verifyRecordedMethodCall, verifySelectedMethodReceiver, verifyCastLossless. Actual product calls 7; no fixture calls.

Retain exact selected source/declaration/receiver/argument/type context and actual branch grants. Only recorded Direct method success publishes callee cache after argument checks; selected source/visibility authority cannot be reopened. Cast context admits only direct unsuffixed numeric literal LC; no TC log/latch or arbitrary call-argument checker through that specialized lane; independent typeOf fallback retains its genuine query effects.

## Completion
Change real signatures and every actual consumer in this exact group using per-entry necessary services. Preserve source/session/owner/type/ParamId/proof/pool/environment/diagnostic identity, original early guards, memo/default/restore/error prefixes and downstream lifetime. Remove unrelated whole compiler authority through facade/capture without splitting coherent passive domain records. IP synthesis appends all expression/span/origin slots and increments nextExprOriginSerial; actual persistent prefixes remain on later failure. Current success-only frame gaps are observed, not approved replacement for adopted all-exit temporary scopes. Relevant normal/reject/boundary/noninterference/failure controls and independent real-boundary review/gates are future product work.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
Other groups and optional/previous C/J/O scopes; language/source/solver/general algorithm/ownership/native/runtime correctness redesign. Product execution/repair/performance/GREEN not part of this audit.



## Adopted Implementation Intake

[com-8ttz](com-8ttz.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-ucze, met-6e6k, met-ia09, met-acfl; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-source-verification.json) retains all main/mixed roles and normative grounds. Saved method/receiver/visibility validation is source call admission; field/cast checks consume selected type/direct literal context. Actual Direct-callee cache publication follows argument success; final use cannot reopen selection.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.

The old `verifyCastLossless` API and its independent applicability check
were removed by [com-q6xg](com-q6xg.md#verification). The source checker
now retains either the primitive operation or a selected Core `From` call.
Review the remaining field and method verification APIs against the
original audit. Do not restore a source cast checker at the verifier boundary.
