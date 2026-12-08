---
id: com-dwp6
status: closed
deps: []
links: [com-mmk9]
created: 2026-10-30T14:45:42Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Narrow Unit array and index shape inputs

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/boolean-shape-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-boolean-shape-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Guarantee and Scope
Narrow the input authority of `exprIsUnit` and `checkIndexKeyType`. The former reads the unit construction shape only. The latter queries the base and checks a key against the established Dictionary key term. Per-entry grants remain distinct; no whole Comp hidden through facade, callback, or capture.

The two audited `valueIsReliablyNonArray` callers must use the ordinary
compatibility check for the complete source value and destination types.
Retire the helper and its syntax and coarse type fallbacks. The affected
local/global binding and return refusals belong to
[com-yeua](com-yeua.md#current-boundary), with check, AOT, demanded ORC,
unused lazy bodies, and valid array/dictionary controls. Preserve the raw
verification boundary and distinction between incompatible and unresolved
types. The [body checking contract](../design/body-checking.md#3-contextual-inference-and-commitment)
owns the compatibility rule.

Keep source, session, owner, binder, proof, cache, and output lifetimes.
Retain the index check's failure latch at its actual key check. Do not
union its authority with the surrounding verifier or literal checker.

## Completion
Change the real signatures and every remaining caller for the Unit and
index APIs, and verify removal of the separate non-array decision at both
former callers. Preserve legitimate writes, restore temporary state on
all exits, and keep valid persistent prefixes distinct.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
Other families/J/C/O/optional/mainC/components; source/type/literal/ownership/array/condition algorithm changes; productrepair/execution/performance/GREEN within audit.

## Adopted Implementation Intake

[com-8ttz](com-8ttz.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-6e6k, met-acfl; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-source-verification.json) records the original audit. Unit shape and gated Dictionary key compatibility have distinct input requirements.

Original audit-time independence does not waive implementation admission.
Preserve the retained Unit and index guarantees and the unaffected callers,
controls, and exclusions. Assignment does not establish implementation success.

The non-array helper removal and its typed refusal verification are recorded
in [com-yeua](com-yeua.md#current-boundary). The source-level Unit contract
removed `exprIsUnit` and its callers in `887b8b8c5`; its accepted controls
are recorded in [com-sby0](com-sby0.md).

## Dictionary key check boundary

Lower routes authored reads and whole-element writes through `Index` and
`IndexSet` calls. An isolated removal of `checkIndexKeyType` kept all 45
CLI outcomes identical and passed all 18 index requirement controls. The
same prototype accepted a direct Raw `verifyAssign` when a
`Dictionary[String, I64]` place received an `I64` key. The corresponding
Raw read still rejected via `tcCheckArrayIndex`.
[Comparison and Raw reproducer](../../../evidence/rejection-domains/diagnostic-domain-implementation/dictionary-index-verifier-boundary.json).

Keep the direct Raw write's compatibility check and source/Raw distinction.
Narrow the key-term selection to receiver type information and run the
existing value checker at the verifier boundary. Coordinate the read-side
lookup and fallback with [com-mq3s](com-mq3s.md) so the same read does not
check the same established Dictionary contract twice. Required controls
include the Raw rejection, a matching key, and the authored Index/IndexSet
operations through their existing call selection.

## Verification

Dictionary key extraction reads only the receiver type and source bytes.
Raw writing uses the shared compatibility check after validating the receiver
and key. Raw reading selects one key term, preferring the resolved receiver,
with the already available structural type as a fallback. It no longer
reacquires the receiver for a second Dictionary check.

All 45 check/AOT/ORC outcomes match the baseline, and 18 Index requirement
controls pass. The native controls exercise both Raw entries, an incompatible
key, a matching key, the structural fallback, and a conflicting cached key
type. Diagnostic continuation retains the first rejection for its owner
across two writes with distinct source locations. Independent review
re-ran the focused native controls and confirmed the API boundaries.
[Verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/dictionary-index-verifier-verification.json).
The wider `checkIndexReadKey` authority remains in [com-mq3s](com-mq3s.md).
