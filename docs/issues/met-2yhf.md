---
id: met-2yhf
status: open
deps: [met-wxn1]
links: []
created: 2026-11-27T15:58:48Z
type: task
priority: 1
assignee: Koji Murata
parent: met-o5z0
tags: [frontend, generics, diagnostics, verification]
---
# Carry resolved projection refusals through owned request lifetimes

Contract: spec08 inherited associated-member uniqueness and docs/design/types-and-evidence.md#associated-member-selection. Read parent met-o5z0 before work. No new source semantics or main/seed/carrier promotion. Preserve candidate identity separately from conformance evidence paths. TDD and independent final review are required; parent certification remains separate.

Consume the common resolver and retained publication result once for Missing/Ambiguous refusals. Replace ProjectionMembers/SourceTypeUseAdmission's declaration-local Boolean authority. Raw public type:/ref: compatibility stays non-Source. Use internally captured SourceTypeUseFailureEvidence plus the original query outcome/occurrence/root/frontier to interpret only an actual owned request; never rerun lookup to classify and never accept an externally supplied failure as Source authority.

Preserve actual authored location (including aliases), failed-builder provenance, signature versus demanded/unrequested body boundaries, same-session cache/retry/drain, eager/whole/session/terminal consumers and no failure insertion into success caches. Cover forged/foreign/member/root/arguments/outcome changes, malformed/unready/limit distinctions and retained diagnostic lifetime. Owned callable signatures reject an absent exact conformance during admission. [com-wr60](com-wr60.md) tracks the required dedicated test for the downstream Raw refusal.

Fresh focused positives/refusals/Raw/native/session controls and gen plus current same-source cost assessment precede parent independent certification. Parent met-o5z0 reconciles all child guarantees and required aggregate gates; this child does not certify com-yeua or stage3.


