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

## Scope

- `FailureDomain.Unimplemented` with the failure-channel token
  `unimplemented`, carried through results, caches and the channel like the
  other domains.
- [Diagnostics design](../design/diagnostics.md) defines it beside `Limit`.
- Classify each current `Limit` producer: the "analysis limit exceeded"
  producers stay `Limit`; closure capture of generic struct and function-typed
  values ("not implemented", com-b1ro) become `Unimplemented`; the nested
  closure literal and the expose C-backend ABI refusals are checked against the
  spec and classified with the reason recorded.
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

