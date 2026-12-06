---
id: met-k93s
status: closed
deps: [com-yo50, com-6ipq]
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

### Fixed where predicates and callable projections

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

[com-6ipq](com-6ipq.md) owns fixed where predicate admission and its fixture
migration. Its closure is required before the integrated projection gate.

A lexical projection on a concrete type requires a visible exact conformance.
Without a where predicate, the eight controls combine the presence of that
conformance, the spelling of the receiver (Self or explicit), and whether the
method is used. Check and AOT/ORC agree. In the positive used controls, the
projection determines the returned Array layout and native and ORC print 91.
Without the conformance, all three entry points give the spec/09 Source
diagnostic even for the unused declaration.

Layout discovery continues to read closed, nongeneric signatures in the
concrete context and signatures with lexical binders in the declaration
context. Admitted open positional and associated-type predicates retain their
recipe; the newly prohibited fixed premise cannot reach layout discovery.
The distinct-instance control still refuses, with the pre-existing
Missing/Ambiguous diagnostic mismatch owned by [met-2yhf](met-2yhf.md).
The pre-existing dependent receiver construction limit remains with
[com-3jtd](com-3jtd.md).

Before closure, recheck the normal callable layout receipts, run the
integrated formal and normal gates, and reconcile the results with the
independent review.

See the [paired carrier evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/nominal-self-selection-checkpoint.json).

## Resolution

The exact source `97c4f753e` reached generation-2 fixed point with
unchanged inputs at 8.390490 s. Six balanced comparisons against
`a574a35a5` gave paired compiler differences of +10.9 ms on the older
input and -2.8 ms on the new input, with identical LLVM per input.
The formal increase of 290.5 ms did not reproduce in that experiment.

The [final verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/nominal-self-selection-formal.json)
records the eight direct layout controls, the passing authored callable layout
cases, and the generation and normal gates. Relative to the latest suite,
the 3,335 cases had 16 new passes and one newly refusing embedded program.
The fixture-only change `db41818af` restored the latter using the same
formal carrier and unchanged product inputs. The 256 pre-existing failures
keep the same result categories and 254 comparable diagnostics are unchanged.

The independent reviewer checked the saved authored root and per-edge evidence,
reconciled the fixed where child and the scoped layout controls, and found the
scope complete. Distinct-instance classification and pre-existing dependent
receiver construction remain with the linked issues above.
