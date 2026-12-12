---
id: com-5tql
status: open
deps: []
links: []
created: 2026-12-12T19:30:55Z
type: bug
priority: 2
assignee: Koji Murata
tags: [frontend, ownership, backend]
---
# Run admitted Inout/Move closures with their declared modes instead of internal errors


## Contract and Observed Gap

Split from [com-xkcb](com-xkcb.md) as the current-feature subset required for
main integration ([com-604k](com-604k.md)). The compiler already admits closure
literals whose parameters are `inout` or `move`, but the declared modes are lost
after the literal: finalized `TypeRef` has no mode vector and dynamic closure
calls build Borrow-only passings. Baseline at `edf4430b`
([evidence](../../../evidence/performance-regression-history/value-passing-implementation/w2-protocol/closure-mode-baseline.json)):
Borrow construction and calls succeed in lazy and eager modes; Inout/Move
construction succeeds only with `--run`, eager construction fails, and calls
fail with internal preparation errors.

Guarantee: every program the frontend currently accepts that constructs or calls
an Inout/Move closure compiles and runs with the declared semantics in check,
AOT and lazy modes. An `inout` argument's mutation is visible to the caller; a
`move` argument is consumed and not used or released twice. No accepted program
reaches an internal preparation error, and no call silently degrades to Borrow.

Decision owner: the declared parameter modes are carried by the finalized
function type and consumed from there by call preparation, BodySignature, Mid
and LLVM. Remove reconstruction of modes from the literal or from call shape.

## Scenarios

- Local closure binding: Borrow, Inout and Move each constructed and called, in
  check, AOT and lazy modes, with mutation and consumption controls.
- Where the frontend accepts a function type that spells the modes: a closure
  passed to and returned from a function with that parameter or result type,
  called there. Record which of these shapes are accepted today.
- Mixed modes in one signature; a closure that captures and also takes `inout`.
- Existing Borrow closures unchanged (regression controls).

## Excluded

Owned by [com-xkcb](com-xkcb.md): mode-distinct function type identity in type
equality, conversion and generic substitution beyond carrying the vector;
mode-mismatch diagnostics; stored function fields, existential and async
closure paths; new source syntax. If a currently accepted shape cannot be run
correctly without those, record it and consult before rejecting it.

## Completion

Target RED before product edits; scenarios GREEN in all three modes; the single
mode authority from finalized type to final consumer with competing
reconstruction removed; normal suite without new failures; independent review.
