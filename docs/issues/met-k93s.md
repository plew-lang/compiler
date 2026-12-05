---
id: met-k93s
status: in_progress
deps: [com-yo50]
links: []
created: 2026-11-28T00:58:13Z
type: task
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Investigate nominal Self in generic projection signatures and bounds

## Question and boundary

Resolve the declaration-scope failure for ordinary generic nominal Self in an
associated projection or explicit bound. This is a required bounded follow-up
of met-wxn1, discovered while isolating met-y2ec. Do not widen call-pattern
matching to conceal declaration admission failures.

The independent input family in meta
`tmp/phase3-forward-frontier/mixed-setup-followups-v47/results.json` uses a fixed
v45 native compiler (hash recorded), fresh complete input copies and invariant
input hashes. All variants retain the separate met-2yhf diagnostic failures;
only the additional target failure is relevant here.

Starting source is RecursiveMixedProjection.pw with `Wrap[R] as Parent` and
`type Item = R`. Replacing only `Wrap[R]#Parent.Item` with `Self#Parent.Item`
inside the method signature refuses at the declaration with "trait view requires
a conformance". Adding `where Self: Parent` instead refuses with "unresolved
declaration type has no lexical parameter dependency". The explicit Wrap[R]
version passes with the call-pattern repair. Do not count these earlier failures
as inference RED for met-y2ec.

## Required actions and completion

Check spec Self/trait-view/bound rules and trace its saved declaration receiver,
source recipe, proof and dependency scope. Compare nongeneric Self, generic
Self, explicit Wrap[R], projection and explicit-bound cases. Establish whether
Self was left as a legacy unbound name or the wrong declaration environment was
used; do not weaken dependency validation or special-case this spelling at a
late consumer. For a confirmed existing-contract defect, produce a minimal RED
and repair from source admission through use, or create a finite mandatory repair
child before closing this investigation. A necessary specification decision
requires user judgement. Preserve the evidence and independent review; a note
that further investigation is needed is not completion.

## Current investigation and implementation checkpoint

The formal `a202e0f5d` carrier rejects both generic and nongeneric
`Self#Payload.Item`; explicit nominal projections, bare Self return, and
an isolated `where Self: Payload` pass. Traces show initial admission
grounds the nominal receiver correctly and matches the concrete
conformance. The second lookup comes from the saved associated-selection
graph with its original raw Self root. Current WIP interprets the stored
root and edges with the same lexical receiver while keeping their
authored identities. Check/AOT/JIT pass direct, inherited, explicit
and selector-argument controls; missing conformance still rejects.
The older combined receiver-record/control with and without
`where Self: Parent` now checks. Internal 24-profile native validation
passes after adapting only the callers of the changed private API.

The candidate interprets each graph node once per replay using the declaration
receiver and verifies every incoming proof. The replay owns its root admission
and checks the authored root and its graph node. This removes the row-ID
inequality as a proxy for the lexical substitution environment.

Two additional cases within the same contract fail on the fixed 4d5225ca9740
carrier. A nominal Self and its explicit nominal type converge to the same
inherited trait instance, but the Self spelling is refused as an unbound
associated type. A conditional nominal conformance supplied by `where Self: P`
is refused as missing in a method signature. The candidate interprets the
lexical type before namespace expansion and saves the prepared where premise
while retaining its authored operands independently. The separate
[com-yo50](com-yo50.md) predicate case remains a compatibility control.

Validation must cover both REDs, explicit and distinct-instance controls,
the existing missing-conformance rejection, and private replay with a
changed authored root, missing evidence and a broken incoming edge.
Confirm Check, AOT and ORC, then formal self-host and independent closure.

### Decision boundary: a closed conditional projection before a call

Candidate `2d6f25ebd` passes the new nominal Self convergence and generic
where-premise controls. The independent review found a remaining distinction:
with an unconditional `Plain as P` whose Item is I64, a nongeneric method
with `where Self: P` and result `Self#P.Item` worked on the baseline, but the
equivalent explicit `where Plain: P` already failed. Both spellings now
produce an internal missing-call-constraint error. Even an unused declaration
triggers a concrete recipe read during layout discovery, before any call plan
exists. The lexical proof query also treats a fully concrete exact clause as
opaque, hiding the independently known conformance. Closed subject plus open
instance (`Plain: P[T]`) is independently useful and must retain its premise.

Without any actual conformance, an unused declaration that only forwards its
`Plain#P.Item` argument under `where Plain: P` also fails internally on both
revisions. Its projection-free counterpart checks successfully. The spec and
existing constant-subject tests establish ordinary where applicability, but
do not settle whether the conditional signature may mention this projection
when no actual conformance is available. Decide that boundary before changing
acceptance. Read declaration recipes during discovery and preserve exact call
proof requirements at executable use. Do not select a witness as a fallback
in the concrete reader. Recheck the fixed and missing conformance, open key,
authored associated equalities and the normal callable layout receipts before
formal self-host and closure.

See the [paired carrier evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/nominal-self-selection-checkpoint.json).
