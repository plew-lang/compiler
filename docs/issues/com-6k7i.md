---
id: com-6k7i
status: open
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
  `Unimplemented` owned by met-2qbc (decision above).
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

