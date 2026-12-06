---
id: met-mfx2
status: in_progress
deps: []
links: []
created: 2026-12-06T13:28:45Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-yeua
tags: [frontend, diagnostics]
---
# Preserve declaration origin for memberwise factory conflicts

## Contract and RED

[Spec 05](../../../spec/spec/02-type-system/05-structs-enums.md) applies the common callable declaration rule to implicit and custom anonymous factories. [Declaration admission](../design/name-lookup.md#shared-overload-declaration-admission) owns that judgment and [diagnostics](../design/diagnostics.md) preserves the authority of its producer.

On carrier `6f7a5ab4747d`, the four existing `reject/factory_memberwise_*collision.pw` fixtures fail with the expected overlap diagnostic but report Unclassified in all 12 Check, compile and ORC rows. The affected producer uses the common overlap relation but drops the existing declaration origin when called from `admitCallableDeclarations`.

## Guarantees and completion

- Carry the existing declaration origin to the overlap producer, using the same exact signature/default handling and conflict decision. Only a definite overlap of the owned declarations returns Source. Other structural errors, including inconclusive comparison, propagate unchanged.
- Keep the public caller-owned check Raw. Confirm the eager and lazy owned frontend entries, Raw frontend analysis and direct Raw check, while preserving the diagnostic and source site.
- Verify the four negative shapes including empty, generic, and default-argument signatures across all three modes. Verify neighboring custom and implicit constructions with disjoint signatures. Obtain independent review.
- No changes to source rules, callable compatibility or diagnostics presentation. [com-kb6f](com-kb6f.md) owns the separate broad API narrowing. The parent owns the aggregate gate.

