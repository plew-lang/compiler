---
id: com-zoij
status: open
deps: []
links: []
created: 2026-12-14T00:13:35Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics, spec]
---
# Decide and enforce the rule for a bound that omits required trait arguments


## Problem

`trait P[K] { type Item }` followed by `fn target[T](value: T.Item) where T: P {}`
ends with `plewc: error: associated-member query requires a complete trait
instance`: no location, Internal domain, raised by `associatedMemberInputFailure`
in `src/AssociatedMembers.pw`. The same bound without the projection is accepted
(exit 0). `T#P.Item` is refused with the located Source diagnostic "a trait view
requires all positional type arguments", and the program without any bound gets
the ordinary Source diagnostic.

The spec forbids omitting trait arguments on the projection side
(`spec/spec/02-type-system/08-traits.md`, near lines 156 and 213). It does not
say whether a bound may name a trait that has required parameters without
arguments, so the accepted declaration and the Internal refusal cannot both be
judged against a written rule.

The internal control is `tests/compiler/frontend/ShortProjectionBoundInstances.pw`,
scenario `open` (registered by com-lcu9). It analyses through the caller-owned
entry, so it expects the documented no-source message without Source authority
(Unclassified); today it gets the Internal refusal above and prints `0`. Stored
compilers narrow the change: the carrier of 2026-11-27 (`149aacd25456`) gives
the located Source diagnostic, the carrier of 2026-12-05 (`f618dcaef0e4`) and
every later one the unlocated message; the commits in that window that route
the shorthand through the new query are `7f77084fc` and `8520aabca` (met-wxn1).
Complete-instance admission at the remaining view entries is
[com-3jtd](com-3jtd.md).

## Guarantee and Scope

A bound that names a parameterized trait without its required arguments has one
written rule, and every reader of that bound follows it: either the bound is
refused where it is written (Source, at the bound), or it is admitted with a
stated meaning and the short projection through it is refused as Source at the
projection. No authored program reaches the Internal refusal.

Decision owner: the spec rule for trait arguments in bounds, then signature
admission. Path: authored bound -> admitted bound instance -> short projection
lookup -> associated-member query.

## Excluded

Default trait arguments and inferred trait arguments (no such feature exists);
projections through complete bounds, which the other scenarios of the harness
control.

## Open question for the user

Whether `where T: P` is legal when `P` has required type parameters. The spec
text must be decided before the repair; the implementation direction follows
from it.

## Completion

The spec states the rule; reject or run fixtures cover the bound alone, the
short projection and the qualified projection in check, AOT and ORC; the `open`
scenario of `ShortProjectionBoundInstances` expects what the decided rule
gives at the caller-owned entry (its present expectation assumes the bound
stays admitted) and passes; independent review.
