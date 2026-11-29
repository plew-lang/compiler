---
id: com-0dx6
status: closed
deps: []
links: []
created: 2026-11-29T08:14:10Z
type: task
priority: 1
assignee: Koji Murata
parent: com-9rt3
tags: [mid, performance]
---
# Design and prove direct indexed mutation in Access

Compare an internal mutation-access representation with an equivalence rewrite of selected get/modify/set. Scope the first implementation to admitted standard Array indexing and nested physical fields using exact callable identity. Access owns the decision and emits a verified interval for backend consumption.

Survey G. See [parent plan](com-9rt3.md) and [pass contracts](../design/passes-and-optimization.md).

## Acceptance Criteria

Document establishment of unique backing and the static proof of nonoverlap, storage and owner stability and absence of invalidating reentry. Preserve key evaluation, bounds, getter/setter effects, reverse writeback and cleanup, including early exit. For nested CoW storage, distinguish outer-to-inner uniqueness preparation from reverse writeback. Include snapshot controls and preserve commit-before-release where replacement can trigger destruction. Identify fallbacks for snapshots, custom accessors and unknown effects. Give met-5e48 concrete eligibility and test controls. Synchronize design if the selected representation changes its contract. Public accessor syntax is outside this task. Record independent review before closure.

## Candidate design for the first implementation

Use the existing access recipes and selected call identities as inputs. For the
first increment, admit one indexed receiver rooted in an exclusively writable
local or synchronous inout parameter, followed by physical fields and a
selected Array append. Verify the selected getter, setter and append wrappers
against their checked bodies and exact Buffer operations (Get, Set, Append).
Function spelling, a standard Array type, or a declaration ID alone does not
prove wrapper effects. A bounded proof may follow forwarding bodies with exact
parameter/field/return correspondence. Unknown bodies, callbacks, suspension,
extra effects, conversions, and independently aliased paths retain the existing
expansion. Inspect the availability of checked wrapper bodies at this boundary
before choosing their proof producer. A missing body in lazy execution must not
force an otherwise unnecessary source check just to optimize.

Access owns selection of the alternative from the frozen recipe, including the
prepared key, the exact receiver path and the resolved operations. Represent an
admitted mutation as a closed operation that cannot publish a raw element pointer
or outlive the reservation. The backend consumes that operation using the
existing typed Buffer lifecycle. A raw Index projection is insufficient:
its pointer emitter bounds-checks and addresses storage without separating
shared array backing. A late LLVM pattern match cannot recover the reservation
or establish equivalent wrapper behavior.

An unconditional outer-detachment alternative would need a prepare/commit boundary. Check the saved key before
preparing changes. When the outer backing is shared, prepare an unpublished
private outer copy and retain its element owners before preparing the inner
append. Keep the original outer owner until preparation succeeds. When the
outer backing is unique, keep its slot unchanged until the inner append's
fallible allocation/arithmetic checks have succeeded. Then commit the appended
value and publish any new outer backing before releasing retired owners.
Separate outer-to-inner and publish inner-to-outer. A proof that the working
outer buffer is private must follow from construction and remain valid through
the closed operation. Exclusive access to the Array slot alone says nothing
about backing owners. Merely invoking the current mutating prepare helper on
the live outer slot is insufficient because it publishes immediately, before
the inner allocation can fail. See [collection lifecycle](../design/collections-and-buffer.md#commit-before-release)
and the [capacity contract](../../../spec/spec/01-basics/02-basic-types.md).

On a private path this removes the owned element temporary and its extra share
of the inner Array. An actual inner snapshot retains its share and triggers
normal inner CoW. An actual outer snapshot keeps its original elements after
publication. The first slice needs no change to public accessor or lifetime
syntax. A general arbitrary-parent mutation interval would additionally need
proof of effects and commit/failure behavior beyond the bounded append case.

### Implementation controls

- Hold the source, carrier and declared std fixed for before/after measurements.
  Verify that the ordinary source path selects the scoped operation and that
  the former getter/setter-owned temporary is absent on that path.
- Verify append order and payload, other fields and blocks, external outer and
  inner snapshots, valid/invalid saved indices, and no duplicate key evaluation.
- Check fallback with custom or nonforwarding wrappers, unknown or effectful
  parents, aliasing, suspending calls and unavailable lazy bodies. Check that a
  forged or malformed execution plan is rejected before emission.
- Exercise outer/inner allocation failure with the original receiver still
  valid and unpublished changes, and check lifecycle/order on success.
  Reuse the private draft append and native CFG controls.
- Measure shared reallocations, copied elements and bytes separately from
  same-source timing and the formal self-host result.

## Design checkpoint

AOT already prepares the required lexical templates during callable dependency
closure (`CheckedProgram.finalizationInputsFor`). This is the candidate source
for an optional forwarding certificate. Bind the certificate to the exact
checked template and finalized call resolutions before consuming it in Access.
The per-body executable request explicitly does not request other bodies.
Unknown availability in ORC therefore selects the ordinary expansion. The
actual certificate producer and its validation remain implementation work.

A smaller candidate avoids detaching the outer buffer early. After confirming
the exact wrappers, exclusive root and index, inspect only outer backing
uniqueness. On the one-owner edge, establish the scoped projection and execute
the existing inner Buffer append (including its ordinary CoW, allocation and
panic behavior). The enclosing slot and bounds cannot change across this exact
operation. On the shared edge, run the unchanged getter/append/setter
expansion. This keeps outer allocation and its failure in the original order.
Do not apply the guard to arbitrary calls or infer uniqueness from inout.
Preserve owner acquisition and the source reservation on both edges.

The adopted rule permits a runtime uniqueness test if the successful edge
preserves the proven conditions until mutation completes. The guarded plan is
the selected first slice. Shared outer backing uses the original expansion,
including its original order of fallible operations. Inner CoW remains the
ordinary Buffer append contract. See [specification](../../../spec/spec/01-basics/03-values.md#in-place-は観測不能な最適化)
and [access design](../design/ownership-and-access.md).

### Guard and reservation placement

The guard reads the original array through the same logical access authority
as the original getter. It uses the applicable runtime ownership mode and
only classifies a live, mutable allocation as unique. A null/immortal backing
or a storage/concurrency mode where the test cannot grant stable uniqueness
takes the original expansion. This decision grants no raw pointer to a caller.

The normal CFG branches to the original expansion or to a closed, typed
mutation with one normal continuation. The direct operation carries the
original reservation provenance, saved key and value, and checked proof of the
selected operations. A writable address exists only during the direct
operation. The existing linear setter scope remains on fallback and cannot
stand in for verifying the direct operation's reservation.

For exact append, existing prefix elements are never retired. The elided
getter/setter owner adjustments are redundant only where the committed value
keeps the existing live children. Destruction that can call user code must
be proven equivalent or left on fallback. Copyability alone implies no such
guarantee.

Required arithmetic, capacity and allocation failures retain the receiver
contract. Removing a synthetic CoW allocation removes the possibility of
failure from that unnecessary allocation. The shared path keeps its original
allocation order.

The private draft fixture now isolates no snapshot, an outer snapshot alone
and an inner snapshot alone, in addition to the existing combined controls.
It passes with the frozen ac8fcfa6 baseline under LLVM 22, including fixed
source and support input checks. This verifies the behavior to preserve.
The prior scoped counts remain the negative control for the structural effect.

## Outcome

Resolved as a design task. Spec `dbfda16` and compiler design `121f0d68`
establish the guarded mutation contract. Independent review of those
revisions and the follow-up through `d217ad9f` checked the reservation,
runtime uniqueness conditions, observable owner lifetimes, failure and
fallback. The review's required clarifications are reflected above.
The focused baseline fixture passed. Product certificate generation, plan
verification and emission, enabled-path controls, copy accounting and
self-host measurement belong to met-5e48.
