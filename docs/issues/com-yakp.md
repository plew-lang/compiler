---
id: com-yakp
status: open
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
