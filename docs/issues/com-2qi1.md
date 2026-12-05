---
id: com-2qi1
status: open
deps: []
links: [com-mmk9]
created: 2026-10-30T14:45:42Z
type: task
priority: 2
assignee: Koji Murata
tags: [verification, frontend]
---
# Reconcile view source admission inputs after removing the legacy count

Evidence: [input-authority answer](../../../evidence/compiler-api-audit/resolutions/view-validation-inputs.json) and [independent review](../../../evidence/compiler-api-audit/review-resolution-view-validation-inputs.json), source 9665094dcec8aa63ed20573b1306a0015058f595. Linked audit [com-mmk9](com-mmk9.md). This issue owns product repair; implementing it is not a prerequisite for the source-only input investigation.

## Current Scope

`3a4a9bf3a` removed `viewSourceCount`. Reconcile the audited input grants with
current source view admission. Follow `checkAuthoredTypeView` and the ordinary
exact trait and extension operations identified by [com-3jtd](com-3jtd.md).
Preserve semantic receiver identity, exact source and lexical evidence, and
the missing, unique, or ambiguous outcome. Coordinate with the formation
owner before changing a shared signature. Close only after confirming which
unrelated grants were removed and which surviving grants still need repair.

## Historical API Scope
Exact API viewSourceCount; actual calls 1. Intern type span; canonicalTraitOwner uses traitOwnerIndex(offset:srcStart) and nameLen equality, not arbitrary same-name lookup. Extension applicability contributes one. Bare conform rows require nonzero exact trait owner, extId0, matching typeId/owner and conformanceSubjectMatches(typeRef). First owner/traitArgs arity contributes one; same owner/arity dedup, differing owner/arity early2. No proof returned and no source success writer.

The legacy grant included type name interning, exact owner checks and extension
applicability. It also exposed unrelated parser, Mid and source publication
state. Current applicability still distinguishes receiver and diagnostic cases.

## Completion
For each surviving audited operation, bound the actual API and delegate grants
and cover their actual callers. Preserve source identity, evidence, diagnostics,
ordering and lifetime. Temporary lexical context restores on all exits and
valid derived pool entries persist. Independently review the producer and
consumer boundaries.

Preserve exact actual caller and source/session/type/proof/pool lifetimes, ordering/defaults, diagnostic provenance, legitimate mutation and error prefixes in the pinned answer. A wrapper or callback retaining unrelated whole compiler authority is not a narrowing. Readonly grants are not writers. Cover relevant normal, rejected, boundary and failure-prefix controls, verify the real producer-to-final-consumer path and remove competing broad signatures. No statement of future GREEN is evidence that the repair has passed.

## Excluded
Other original J/C/O/optional/U, source/view/name/ownership/type/solver/general checker algorithms, product changes/execution/performance/GREEN within this audit.

## Adopted Implementation Intake

[com-8ttz](com-8ttz.md) classifies the exact confirmed scope as required existing-feature phase3 conformance. Required admission owner(s): met-ia09, met-6e6k; actual tk prerequisites retain this open repair.

[Scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-source-verification.json) retains the original count audit. Current admission preserves the exact selected source and complete trait instance, along with nominal identity, extension applicability and lexical proof context.

Original audit-time independence does not waive this implementation admission. Preserve the original finite guarantee, actual callers/delegates, controls and excluded optional/new-feature scopes. Assignment is not product repair/GREEN.
