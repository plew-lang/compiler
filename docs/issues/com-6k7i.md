---
id: com-6k7i
status: open
deps: [com-w8jx]
links: []
created: 2026-12-18T05:16:50Z
type: task
priority: 1
assignee: Koji Murata
tags: [diagnostics, failure-domain]
---
# Add an Unimplemented failure domain for spec-admitted programs the compiler does not support yet

## Decision

User decision 2026-12-18 (com-kq6m design question 2): a refusal of a program
the specification admits, or of behavior it requires, that this compiler does
not implement yet gets its own failure domain, `Unimplemented`, distinct from
`Limit`. `Limit` keeps only deliberate bounds with no planned change, such as
the specification's fixed analysis depth and resource bounds. The name follows
GCC's "sorry, unimplemented"; `Todo` reads as a work note on a user-visible
channel, `Unsupported` suggests a permanent refusal, and `Pending`/`Deferred`
already name internal states.

A remaining `Unimplemented` refusal marks unimplemented specification: every
producer and every fixture that expects one names its owning open task, so
closing that task finds each refusal to turn into a positive.

User decision 2026-12-18 (option A): `Unimplemented` also covers a refusal whose
eligibility the specification leaves undecided while an open task owns that
decision. The expose C-backend ABI refusals of managed parameters and results
(`String`, `Array[T]`, `Ref[T]`, `Buffer[T]`; spec 15 lists boundary-type
eligibility as undecided) become `Unimplemented` owned by
[met-2qbc](met-2qbc.md). Closing met-2qbc then fails the owner check, which
forces each refusal to become either an implementation (admitted form) or a
`Source` rejection (prohibited form). Rejected option B kept them `Limit` and
widened `Limit` to pending decisions: that mixes permanent bounds with refusals
that will change and leaves them outside the owner check. Source is not
available because the specification does not prohibit them. Consequences:
`Backend/Llvm/ProvidedFns.pw` producers carry `unimplemented-owner: met-2qbc`,
the expose-managed lane of `tests/tooling/test-rejection-domains.py` expects
`unimplemented`, met-2qbc's "retain precise Limit refusal" reads
`Unimplemented`, and the diagnostics design states the pending-decision case.

User decision 2026-12-18 (recommended option a1/b1, with spec addition): the
`Limit` refusal "cannot establish equivalent inherited associated bindings for
this existential target" (`Codegen/ExistentialInterfaces.pw`
boundExistentialEquations), missing from the original scope, becomes `Source`.
Spec 08 gains one rule shared by `any` and `where`: when inherited associated
bindings reach one merged parent instance, they must be provably equal;
otherwise the constraint is a source error where it is written. Cases, with
`trait Source[A] { type Item }`:

- a, provably different: `trait Pair[A, B]: Source[A, Item = I64] +
  Source[B, Item = String]` used as `any Pair[I32, I32]` -> error.
- b, not provably equal: `trait Pair2[A, B, C, D]: Source[A, Item = C] +
  Source[B, Item = D]` used as `any Pair2[T, T, T, U]` -> error; write
  `any Pair2[T, T, T, T]` when equality is intended. No instantiation-time
  check (option b2); a merge substitution can create is decided at the
  written type (option beta below).
- c, equal: `Source[A, Item = I64] + Source[B, Item = I64]` as
  `any Same[I32, I32]`, and ordinary diamonds -> accepted.

The trait declarations themselves stay valid. Grounds: the binding is an
output constraint no type can satisfy twice; Rust and Swift (checked locally
with rustc 1.97.1 and Swift 6.2.3) reject both a and b where a generic
constraint is written, and accept them silently only in existentials, which
leaves an uninhabited first-class type. Rejected alternatives: declaration-time
unification over each trait's ancestors (option D) cannot cover where-clause
conflicts composed at the use site (`where P: L + R`, or two bounds on one
instance), so the general conformance-path check must stay and D would add a
second rule and a new unifier; rejecting every diamond contradicts spec 08;
keeping `Limit` contradicts its definition. The where path already rejects
these through the general conformance-path uniqueness check.

User decision 2026-12-18 (option A): [com-8b1m](com-8b1m.md) is folded into
this task. Implementation found that the conflict detector runs from member
access and Mono witness realization (`boundExistentialInterface` callers),
none of which holds the written receipt the [diagnostics
design](../design/diagnostics.md) requires before assigning `Source`. The
decision therefore moves to admission of each written `any` type, whose
receipt grants source authority, so an unused `any Pair[I32, I32]` parameter
is rejected too; the member-access path then treats a conflict as an internal
invariant. Rejected option B kept `Unclassified` here and deferred `Source` to
com-8b1m, leaving a known source rule unclassified on main.

User decision 2026-12-18 (option beta, after independent review): a merge
that substitution can create is decided where the `any` type is written. The
earlier claim that instantiation needs no check was wrong. The review reached
the conflict from valid written types and got the `Internal` report:

- `struct Box[T] { val v: any Pair[T, I32] }` with `fn f(b: Box[I32])` and
  `b.v.tag()`: `T = I32` merges `Source[I32]` (reported Internal at check).
- `fn walk[A, B, C, D]` whose body holds `Array[any Pair2[A, B, C, D]]` and
  calls the own member `x.own()`, called as `walk(a: 1I32, b: 2I32, c: 3I64,
  d: "s")` (reported Internal at lowering).

A value is not needed (an empty array suffices) and the trait's own members
stay callable, so the merged type is reachable. Rule: when two inherited
parent instances of one trait in a written `any` type can become the same
instance for some choice of the type parameters in scope (their arguments
unify; an associated projection or other opaque type unifies with anything),
the inherited bindings must be provably equal under that unification;
otherwise the written type is a source error. Results:
`any Pair[T, I32]` and `any Pair[T, U]` are errors (spec 08 example e,
currently accepted, changes); `any Pair[I32, I64]` stays valid;
`any Same[T, U]` (both `Item = I64`) and `any Mirror[T, U]` (`Item = B` and
`Item = A`, equal once `A = B`) stay valid. With this rule no substitution
creates a conflict, so bound-interface consumers keep reporting one as
`Internal`. Rejected option alpha checked each substitution site (struct and
enum arguments, calls, body instantiation): the report lands far from the
cause, for `walk` at a caller whose signature mentions no `any`, and every
instantiation path needs Source evidence (the rejected option b2). The
`where` path needs no change: a merged conflicting bound leaves no conforming
type, so the call fails as an unsatisfied bound, never as `Internal`. The
conflict stays a typed `BoundExistentialBuild` value; the written-type check
owns a dedicated `ExistentialBindingRefusal` whose saved type-use evidence is
the only Source authority.

Review findings to settle in this task (independent review of 4326a2645):

- Written bindings must count as proof: `any M[Out = I64]` over an inherited
  `Out` is valid but rejected now. User decision 2026-12-18 (option A):
  `any` binds inherited associated types too (spec 08 formation), and this
  case moves to [com-hsw0](com-hsw0.md), which owns inherited bindings in
  `any` formation. This task keeps the rule and its other findings.
- The message must name the merged instance and both bindings (scope below);
  the current text names only `Source.Item`.
- Admission of an unused `any` must not reach the ancestor expansion cost:
  `trait Grow[A]: Grow[Array[A]] {}` with `fn f(x: any Grow[I32]) {}` passes
  in 0.1 s at the old carrier and runs over 40 s now. Admission must build
  the interface under option beta, so the expansion itself is made cheap here:
  candidates are bucketed by a structural shape consistent with type identity
  instead of comparing every pair of growing arguments before the
  4096-ancestor limit, and an inherited instance whose arguments nest deeper
  than 128 (the structural-overlap analysis depth) stops the expansion. Without
  that bound the cheap expansion reached 4096-deep terms and overflowed the
  stack of the recursive term readers. The growing chain then refuses as `Limit` (spec 06
  fixed analysis limit) for both the unused and the used form
  (`tests/compiler/frontend/test-existential-expansion-limit.py`).
- `docs/design/representation-and-abi.md` and com-fsuq still say `Limit` for
  the managed expose refusals.
- Missing fixtures: concrete used parameter and result rejects, the two
  substitution cases above as rejects at the written type, accepted
  `any Pair[I32, I64]`, generic `any Same[T, U]` and `any Mirror[T, U]`.
- The owner check finds producers and existing markers only; the diagnostics
  design must not claim it finds a test that expects `unimplemented` without a
  marker, or the check must do so.

Second independent review (d1ec32842; normal suite 20261218T150822-test-b06d8e
equal to baseline, self-host 20261218T152151-self-host-b9b898 median 8.974964 s)
found no substitution path to the Internal conflict, and these open points:

- B1: determined projections are not normalized before the merge analysis, so
  `any Pair[K#Mk.Out, I32]` (concrete `Out = I64`) and `any Pair[G#Mk.Out,
  I32]` under `where G: Mk[Out = I64]` are rejected as mergeable. The overload
  relation has the same gap; filed as [com-w8jx](com-w8jx.md). Decision (user,
  2026-12-19): this task waits for com-w8jx and completes after it, so the
  merge analysis never lands rejecting determined projections; the B1
  fixtures belong to com-w8jx and are rechecked here.
- B2: the unifier records no binding between a parameter or projection and a
  projection (`structuralOverlap` returns Unproved), so `any Mirror[T, G.Out]`
  is rejected although its bindings are equal under `T = G.Out`. Fix here:
  treat an undetermined projection as a unification variable of its own.
- S1: `existentialTypeText` spells function types as `fn[I64, a = I32]` and
  drops the trait qualifier of `G#Mk.Out`; fix here.
- S2/N3: record the RED/validation runs here and the candidate change in the
  worklog; the diagnostics design must not claim that orphan source markers
  are checked.
- N1: the merge analysis is O(N^2) per written `any` over same-owner
  ancestors and is not cached per bound interface; measured cost is within
  noise but the median is 8.97 s against the 9.0 s limit.

Follow-up owned elsewhere: [com-z05k](com-z05k.md) fixes the where-path report, which points at line 1 of
the inherited trait declaration with an unspecific ambiguity message.

## Scope

- `FailureDomain.Unimplemented` with the failure-channel token
  `unimplemented`, carried through results, caches and the channel like the
  other domains.
- [Diagnostics design](../design/diagnostics.md) defines it beside `Limit`.
- Classify each current `Limit` producer: the "analysis limit exceeded"
  producers stay `Limit`; closure capture of generic struct and function-typed
  values ("not implemented", com-b1ro) become `Unimplemented`; the nested
  closure literal refusals (the spec does not prohibit nesting) become
  `Unimplemented` owned by com-b1ro; the expose C-backend ABI refusals become
  `Unimplemented` owned by met-2qbc (decision above); the existential
  inherited-binding conflict becomes `Source` with a message naming the merged
  instance and both bindings (decision above).
- Spec 08 rule for merged inherited associated bindings, shared by `any` and
  `where`, with the a/b/c examples, the option beta rule for merges that
  substitution can create (example e becomes an error), and the corrected
  reachability argument; spec and design synchronized.
- Decide the conflict when a written `any` type is admitted (folded
  com-8b1m): parameters, locals, results and generic targets, used or not,
  reported at the written type; member access and witness realization treat a
  conflict as `Internal`.
- Fixtures: reject cases a and b at the written type, including an unused
  parameter, and the review's missing cases (decision above); run case c and
  an ordinary diamond.
- A registration check that every `Unimplemented` producer and expecting
  fixture names an open owner task.
- Update the failure-channel and rejection-domain controls and the capture
  limit profile for the moved refusals.

## Excluded

Implementing any refused feature; the narrower-than-spec capability refusals
themselves ([com-rszh](com-rszh.md) uses this domain for them).

## Completion

RED: controls that require `unimplemented` for the moved producers and the
owner registration; implement; normal suite (and the ASan B profile where the
capture limits are registered); independent review.


Progress 2026-12-19 (implemented in 2301d0159 on feature/source-aggregate-facts;
validation below):

- B2: the merge analysis uses the shared structural unifier
  (`structuralOverlap`, `Codegen/Lower/Registration.pw`) with
  `StructuralProjections.Variables`: a type parameter and an undetermined
  projection are unification variables, and a projection is opaque, so the
  variables of its receiver do not occur in it (`G` against `G#Mk.Out` binds
  in either order; `G` against `Array[G#Mk.Out]` merges). The overload
  relation passes `StructuralProjections.Unproved`, where a projection stays
  unproved. The policy and its soundness are recorded in
  [types-and-evidence](../design/types-and-evidence.md) section 3. RED on
  the 02debc4a6 fixed point, GREEN on the candidate: run
  existential_inherited_binding_projection_merge (admission of both orders,
  the receiver forms and `Pair2`, and member and index calls that instantiate
  distinct and merging instances, including `G = G#Mk.Out` through
  `Loop#Mk.Out = Loop`), reject existential_inherited_binding_projection_unequal
  and existential_inherited_binding_projection_receiver_unequal (controls).
  Iterating an `Array` of these types with `for` at instantiation fails before
  this change too, for any element type with a projection argument (not
  specific to existentials); filed as [com-lr5x](com-lr5x.md), which adds the
  `for` loops of the run fixture to its calls.
- S1: `existentialTypeText` spells function types as `fn[I64, a = I32]` and
  drops the trait qualifier of `G#Mk.Out`; fix here.
- S2/N3: record the RED/validation runs here and the candidate change in the
  worklog; the diagnostics design must not claim that orphan source markers
  are checked.
- N1: the merge analysis is O(N^2) per written `any` over same-owner
  ancestors and is not cached per bound interface; measured cost is within
  noise but the median is 8.97 s against the 9.0 s limit.

Follow-up owned elsewhere: [com-z05k](com-z05k.md) fixes the where-path report, which points at line 1 of
the inherited trait declaration with an unspecific ambiguity message.

## Scope

- `FailureDomain.Unimplemented` with the failure-channel token
  `unimplemented`, carried through results, caches and the channel like the
  other domains.
- [Diagnostics design](../design/diagnostics.md) defines it beside `Limit`.
- Classify each current `Limit` producer: the "analysis limit exceeded"
  producers stay `Limit`; closure capture of generic struct and function-typed
  values ("not implemented", com-b1ro) become `Unimplemented`; the nested
  closure literal refusals (the spec does not prohibit nesting) become
  `Unimplemented` owned by com-b1ro; the expose C-backend ABI refusals become
  `Unimplemented` owned by met-2qbc (decision above); the existential
  inherited-binding conflict becomes `Source` with a message naming the merged
  instance and both bindings (decision above).
- Spec 08 rule for merged inherited associated bindings, shared by `any` and
  `where`, with the a/b/c examples, the option beta rule for merges that
  substitution can create (example e becomes an error), and the corrected
  reachability argument; spec and design synchronized.
- Decide the conflict when a written `any` type is admitted (folded
  com-8b1m): parameters, locals, results and generic targets, used or not,
  reported at the written type; member access and witness realization treat a
  conflict as `Internal`.
- Fixtures: reject cases a and b at the written type, including an unused
  parameter, and the review's missing cases (decision above); run case c and
  an ordinary diamond.
- A registration check that every `Unimplemented` producer and expecting
  fixture names an open owner task.
- Update the failure-channel and rejection-domain controls and the capture
  limit profile for the moved refusals.

## Excluded

Implementing any refused feature; the narrower-than-spec capability refusals
themselves ([com-rszh](com-rszh.md) uses this domain for them).

## Completion

RED: controls that require `unimplemented` for the moved producers and the
owner registration; implement; normal suite (and the ASan B profile where the
capture limits are registered); independent review.


Progress 2026-12-19 (implemented in 2301d0159 on feature/source-aggregate-facts;
validation below):

- B2: the merge analysis has its own unifier
  (`existentialMergeUnify`, `Codegen/ExistentialInterfaces.pw`) in which a
  type parameter and an undetermined projection are unification variables;
  the overload relation keeps `structuralOverlap`, where a projection stays
  unproved. A variable that occurs inside another projection's receiver
  (`T` against `T#Mk.Out`) records no equation, so such a merge stays
  unproved and is rejected unless the bindings are equal without it. RED on
  the 02debc4a6 fixed point, GREEN on the candidate: run
  existential_inherited_binding_projection_merge, reject
  existential_inherited_binding_projection_unequal (control). Iterating an
  `Array` of these types with `for` at instantiation fails before this change
  too, for any element type with a projection argument (not specific to
  existentials); filed as [com-lr5x](com-lr5x.md).
- S1: `existentialTypeText` spells `fn(value: I32) -> I64`, `diverge fn()`,
  `sendable fn() -> I32`, `any sendable Shape` and `G#Mk.Out`; reject
  existential_inherited_binding_function_text (RED `fn[I64, value = I32]`
  and `fn[]`) and existential_inherited_binding_sendable_text (RED: both
  sides spelled without `sendable`), and the
  existential_inherited_binding_undetermined_projection expectation now
  reads `Source[G#Mk.Out]`.
- S2/N3: `tests/tooling/test-unimplemented-owners.py` now checks every
  source marker, not only those beside a producer (control "orphan source
  marker", RED before), so the diagnostics design's claim holds.
- N1: pairs are formed within each owner group; the per-term cache
  (`checkedExistentialTerms`) is keyed like the bound interface.

Validation of 2301d0159 (2026-12-20): build 20261219T165318-build-35c60a
passed; normal suite 20261219T165830-test-220bb3, inputs unchanged, 196
failures, the same set as the baseline 20261219T093843-test-c7195e (no new
failure, none fixed), so the com-w8jx B1 fixtures and the new fixtures above
pass; `tests/tooling/test-unimplemented-owners.py --self-test` passes (9
controls).
Self-host 20261220T015406-self-host-b79e7f (carrier ca8bf2b5f519, compiler
HEAD d3c2ac00f, whose `src` equals 2301d0159): inputs unchanged, median
9.111786 s (limit 9.5 s; 02debc4a6 was 9.048552 s).

Third independent review (2301d0159) and dispositions:

1. B2 was asymmetric: `G` against `G#Mk.Out` recorded no equation, the
   reverse order bound the projection, so `any Mirror[G, G#Mk.Out]` was
   rejected and `any Mirror[G#Mk.Out, G]` accepted. Fixed in b07fffb9d: the
   merge analysis uses the shared `structuralOverlap` with opaque projection
   variables (B2 above), which also admits `G` against `Array[G#Mk.Out]`
   (finding 6, spec 08 says a projection may equal any type; no spec change).
2. `sendable` function and existential types lost `sendable` in the report;
   fixed with existential_inherited_binding_sendable_text.
3. The worklog did not name the candidate; updated at closing.
4. The ASan B profile had no result. Gate 20261220T021133-asan-f1f65c failed
   the capture-limit check only because the output directory of an earlier
   gate run (20261218T124911-asan-433715) persisted in `/tmp/plew_asan`;
   `tests/harness/asan-compile-corpus.sh` now clears it (80e321ee9).
5. The merge analysis duplicated the structural unifier; merged into one
   with a projection policy and recorded in
   [types-and-evidence](../design/types-and-evidence.md) section 3.
6. See 1.
7. The run fixture instantiated nothing; it now calls member and index
   operations on distinct and merging instances.
8. Single-letter labels of the unifier and the merged-binding equality are
   now suppressed positional labels; the fixture comment is re-wrapped.

Out of scope findings: `fn g(x: Unit) {}` (no type `Unit`) is accepted when
unused, owned by [com-3pyg](com-3pyg.md); function type identity ignores
parameter passing modes, filed as [com-0oju](com-0oju.md) (same root as
com-5tql).

Validation of 80e321ee9 (2026-12-20): build 20261220T022823-build-4b99b4
passed; normal suite 20261220T023339-test-cc8a83, inputs unchanged, 196
failures, the same set as the baseline; ASan gate
20261220T024704-asan-ee9a18: A clean, B 2737/2896 with the same 159 non-ASan
failures as 20261218T124911-asan-433715 and no sanitizer report, the
closure capture limits pass under ASan (24 modes, 19 precise Unimplemented
refusals), then the gate stops at the ownership link (com-8g8d); self-host
20261220T030313-self-host-0ada58, inputs unchanged, median 9.109013 s.

