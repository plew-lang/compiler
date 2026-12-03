---
id: com-yakp
status: in_progress
deps: []
links: []
created: 2026-12-03T05:57:48Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Preserve inherited existential method conditions through authored signature admission

The ordinary gate existential-interfaces-private passed in adopted run 20261127T121111-test-c32d9f and in the next two comparable runs panics after inherited Self result re-erasure and before the inherited conditions marker. The unchanged standalone Conditions.pw fixture (SHA-256 51309adc570ed163935c8b86dacccec8e2cde2cc4c70a1f737d673546a4209be) passes --check in the adopted carrier. Both Nov 30 and Dec 2 optimized carriers reject it at the BadPayload implementation on line 13 with Internal: authored signature changed its where clause count. Verify the written conditional availability contract, trace where the requirement condition and implementation signature are compared, and fix the owning boundary. Preserve the Good target positive, the Bad target whose method is unavailable, and negative mismatched-signature controls. Completion includes the source control, the full private harness, and independent review. Previous gate provenance is met-6hrd.

The authored signature reader counted every function-bound row. Conformance
admission also adds bounds needed in a witness body, with no authored clause
on that witness. The same mismatch reproduces on a202e0f5d for Conditions,
existential_method_condition_witnesses, existential_unavailable_member_formation,
trait_method_inherited_constraint and trait_via_bound_scope.

The repair distinguishes the producer of each effective bound. Authored
admission still matches exact source and enclosing implementation clause IDs,
order and terms. An extra body assumption is accepted alongside them only
when the completed conformance plan owns the exact bound row at the recorded
slot and its public requirement evidence agrees with that row. Other bound readers continue to receive the effective premises.
The private condition gate also checks that evidence from another witness
cannot justify an unauthored bound, and that an exact duplicate or raw row
replacement cannot inherit the original plan position.
