---
id: com-0dx6
status: in_progress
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

Document the compile-time proof of unique backing, nonoverlap, storage and owner stability and absence of invalidating reentry. Preserve key evaluation, bounds, getter/setter effects, reverse writeback and cleanup, including early exit. For nested CoW storage, distinguish outer-to-inner uniqueness preparation from reverse writeback. Include snapshot controls and preserve commit-before-release where replacement can trigger destruction. Identify fallbacks for snapshots, custom accessors and unknown effects. Give met-5e48 concrete eligibility and test controls. Synchronize design if the selected representation changes its contract. Public accessor syntax is outside this task. Record independent review before closure.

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

The mutation needs a prepare/commit boundary. Check the saved key before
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

The spec03 wording explicitly requires static proof of buffer uniqueness for
physical in-place mutation. Confirm whether dominance by a runtime
unique-backing test, plus static proof that exclusivity preserves the result
through the bounded operation, meets the intended contract. With a strict
pre-entry interpretation, the guarded candidate cannot cover the incoming
inout builder without a new static fact or a different storage design. An
unconditionally staged outer backing is a separate candidate, but it needs
transactional preparation and correct failure precedence. The runtime helper
currently retires old backing and publishes immediately, so issuing it on the
live outer slot before the inner append is not a proof. No product change or
copy reduction is claimed by this checkpoint.

Specification history confirms that the static condition predates targeted
exclusivity checks. Spec commit `91caae1e` retained the three static conditions
and changed only the surrounding rule to permit runtime checks for inout
exclusivity. That permission does not establish permission for a
uniqueness-guarded optimization with a copy fallback. Keep the guarded plan
pending a decision on the meaning of static proof for that path.
