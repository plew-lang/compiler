---
id: com-6k7i
status: in_progress
deps: []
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
  check (option b2).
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

Instantiation needs no separate check: `fn take[T, U](p: any Pair[T, U])`
keeps Source[T] and Source[U] distinct, so its written type is valid; with
T = U no type can conform to the merged target, so no value is boxed, and the
generic body cannot call the merged members (`p.tag()` is an ambiguous call,
checked at candidate 6ecd45179). Bound-interface consumers therefore report a
conflict as `Internal`. The conflict is a typed `BoundExistentialBuild`
value; the written-type check owns a dedicated `ExistentialBindingRefusal`
whose saved type-use evidence is the only Source authority.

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
  `where`, with the a/b/c examples; spec and design synchronized.
- Decide the conflict when a written `any` type is admitted (folded
  com-8b1m): parameters, locals, results and generic targets, used or not,
  reported at the written type; member access and witness realization treat a
  conflict as `Internal`.
- Fixtures: reject cases a and b at the written type, including an unused
  parameter; run case c and an ordinary diamond.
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

