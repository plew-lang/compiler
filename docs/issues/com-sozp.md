---
id: com-sozp
status: in_progress
deps: []
links: []
created: 2026-11-02T21:30:20Z
type: bug
priority: 2
assignee: Koji Murata
tags: [mid, verification]
---
# Reject failed Mid rewrites and forbidden executable terminators at their stage

## Contract and audit evidence

Follow the existing diagnostics, verification and owning stage contracts. Origin: [com-6lza](com-6lza.md), [finite assignment evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json), unit `MID-STAGE-ADMISSION`. Audit findings are source-backed unless the referenced evidence explicitly records executed controls; no product repair or GREEN is implied.

## Ownership and finding

B060 false/None+body0 can form intermediate Ok; B062 direct executable verifier accepts minimal raw Open. Correct returned failure and stage validation without assuming ordinary source or full pipeline false success.

Finding references: MID-INSTANTIATION-EMPTY-HANDLE-NONE-ERROR, MID-EXECUTABLE-OPEN-TERMINATOR-ADMISSION.

## Covered source boundary

- Instantiate1380/1388-1390/1406 and Statement700-736
- Prepare45-50/access1011-1012
- Verify814-1089/Types205-247/Structure60-67 Open stage predicate

## Guarantees and scenarios

- Deliberate unsupported statement/noncall false with otherwise valid raw fixture gives typed failure, never successful0 handle.
- Minimal one-block zero-local Open rejected by executable verifier; contrast Return Unit/Abort/Unreachable and explicitly intended earlier stage policy.
- Valid Prepare stage order/tokens unchanged; failed raw artifact is validator refusal, not new panic.

## Excluded

- No arbitrary mutable Comp resilience, normal-source miscompile claim or new executable opcodes.

## Completion

Inspect the pinned finding and current owner preconditions before implementation. Establish meaningful RED for the exact defect and preserved positive/boundary controls, then repair producer through final consumer and remove competing interpretation. Verify all returned exits/publication obligations in scope, run affected gates, obtain independent review, and record revisions/results. Do not close from added checks or audit assignment. No mass panic conversion, surviving-host recovery, changed public CLI code/format or unspecified syntax policy is authorized by this ticket; request any required decision before adoption.

Actual accepted admission connections are recorded in [dependency adoption](../../../evidence/compiler-failure-audit/dependency-adoption.json), after scope/cycle review. Product repair and gates remain outstanding.

## Fixed-carrier RED

At compiler revision `43fdaeeef`, the native probe in meta scratch
`tmp/com-sozp-red.bUJmvc/tests/compiler/frontend/MidStageProbe.pw` used the
carrier from `20261207T140959-self-host-cca3cb` with the pinned Syntax cache.
The executable verification accepted a one-block, zero-local Open body.
Both an unsupported statement and an unsupported non-call terminator
published `Result.Ok` with canonical body ID zero through
`MidInstantiatedBody.instantiate`. Valid Return Unit, Unreachable and Abort
passed executable verification, valid instantiation succeeded, and the earlier
verification of the Open body succeeded. The runtime assertions reached and
reported all three defects before failing.

Keep the probe through the final comparison. Place stage admission at the
existing Mid boundary and reuse the terminator opcode policy. The successful
instantiation result must be constructed only after body publication. Preserve
the first specific cause when a rewrite supplies one and keep stage-specific
rejections distinct from source diagnostics.

## Verified outcome

`145727c1a` makes canonical instantiation return a Result. Its only success
path publishes a body first. The preparation adapter consumes the Result
without reinterpreting a missing cause. Rejected statements, missing or
invalid terminators, and failed nested rewrites retain typed causes. The
executable verifier uses the existing parametric-opcode predicate in its
existing block walk. Earlier structural verification and preparation order
are preserved. The unused second non-call terminator rewrite was removed.

At `fcf526b9d`, the final carrier passed 13 affected standard run fixtures,
the global callable origin control, and the canonical production gate. The
new run fixture requires unchanged body count on failure, a published
positive body, exact typed causes, and correct block coordinates for
reachable and unreachable Open. The scoped diagnostics gate passed all four
cases after its internal declaration-ownership fixture was migrated to the
already-adopted structural payload. That fixture failed to compile at the
same location on the old source and carrier. The corrected fixture passed
on both with exact stdout/stderr and unchanged source-domain assertions.

Formal self-host `20261207T231522-self-host-61311c` at `fcf526b9d`: unchanged
inputs, generation 2 fixed point, 8.651840 / 8.206540 / 8.285801 seconds,
median **8.285801 seconds**. Carrier SHA-256
`da1cef3bed23e789733fc7adbe6dd37e9cd5bb9bc4e3e2fcba36f2a750c93ff2`;
measured compiler SHA-256
`ce27824d26b3ff3ce39a1f16f4e82e2dceb32ee0911f6e2c2a2e6a9bbefed2bd`.
This is within the 9.0-second limit and recent variation. Independent review
found a duplicate diagnostic-name match in a fixture; it now uses the
diagnostic owner's description. Re-review accepted the final controls, the
fixture setup repair, and the constant work in the existing traversal.
Whole normal reconciliation and the phase-wide gates remain separate.
