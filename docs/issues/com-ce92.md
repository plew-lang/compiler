---
id: com-ce92
status: closed
deps: [com-fatn]
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [verification]
---
# Migrate tests that use newtype as a fixture

Inventory affected Syntax and compiler fixtures by the guarantee each asserts. Replace `newtype` in tests for retained behavior with normal structs or another equivalent fixture, keeping diagnostic intent and the real execution path. Assign `newtype`-only fixtures to removal with the old expectation recorded. Add old-carrier acceptance controls for the removed syntax, including public and generated forms where previously accepted.

For example, retain the ordinary conditional evidence, missing/foreign/replaced evidence rejection, and final-consumer checks in [interface_boxing_conditions](../../tests/fixtures/run/interface_boxing_conditions.pw), while retiring its two-layer newtype case. Migrate `syntax/tests/TraitViewMalformed.pw` and verify its original view diagnostic and source location against a corresponding valid view; rejection of the removed declaration would mask the intended failure.

## Acceptance Criteria

Mapped retained controls pass against the pinned old baseline or retain an identified pre-existing failure. Record old-carrier RED for the new rejection assertions and preserve expected-acceptance controls under the relevant validation modes. Remove purely obsolete fixtures as part of the producer or consumer changes and retain a map to their disposition.

## Migration checkpoint

[Inventory and preserved paths](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-fixture-inventory.json) enumerate 112 pre-removal compiler test files and the two Syntax package tests. Each entry records the condition exercised and its planned disposition. Retained cases and companion paths are mapped to their verified replacements. The retired cases retain their frozen expectations and designated removal owner.

The pinned carrier sees the new ordinary and public declaration controls as valid in check, JIT and AOT. Both part controls reach impl-only admission and reject there, leaving the intended parser diagnostic RED. The two Syntax test migrations pass on the pinned carrier. Both parse routes validate the four view errors at exact offsets and accept the valid contrast.

The AOT boxing fixture now passes on the pinned carrier after removing its two inherited-newtype cases. It still checks three conditioned slots, two inactive slots, missing/foreign/replaced evidence, and actual Mid preparation. The ordinary Service also includes the unconditional Marker.number slot. The previous assertion demanded conditions for every callable slot, while the ordinary supertrait slot has none. It is now checked separately. The projected inherent receiver migration deliberately retains the same existing diagnostic of [com-3jtd](com-3jtd.md).

The second migration keeps ordinary type-shape, storage, enum payload copying, syntax freezing, visibility, and projected view controls. Fixture renames and companions are mapped in the inventory. The same pinned carrier passes the three native private Frontend checks, the two direct native checks, and all 105 qualified-reference checks. Two retained run fixtures reproduce their earlier failure: projected inherent receiver admission ([com-3jtd](com-3jtd.md)) and `projected_destruction_shape` at the identical assertion requiring a projection on the original Holder field. The latter is a fixed-input baseline comparison for the later suite reconciliation.

`RemovedNewtype.pw` in Syntax reaches the declaration acceptance assertion on the old carrier. It also checks the public declaration refusal, valid ordinary declarations, and continued use of the old contextual spelling as a function name.

## Independent closeout

The independent reviewer verified 49 retained normal cases, their source hashes, 26 moved cases, and 56 companion paths. The pinned carrier gives 45 passes and four previously identified failures. The positive projection cast passes check and linked AOT/ORC. The recursive-projection Limit is preserved by the ordinary field fixture, with the same line and diagnostic in the three modes. The existing Source-only classification mismatch is recorded in [com-yeua](com-yeua.md). Retired inputs and dependent harness entries are assigned to the Syntax/frontend or downstream removal task. Product rejection and the combined suite gate remain with those successor tasks.
