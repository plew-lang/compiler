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
# Reject a trait constraint that omits required trait arguments at the constraint


## Problem

`trait P[K] { type Item }` followed by `fn target[T](value: T.Item) where T: P {}`
ends with `plewc: error: associated-member query requires a complete trait
instance`: no location, Internal domain, raised by `associatedMemberInputFailure`
in `src/AssociatedMembers.pw`. The same bound without the projection is accepted
(exit 0). `T#P.Item` is refused with the located Source diagnostic "a trait view
requires all positional type arguments", and the program without any bound gets
the ordinary Source diagnostic.

Decided (user, 2026-12-14): a trait constraint that names a trait with
positional type parameters without all of them is a compile error at the
constraint. The spec states it in `spec/spec/02-type-system/08-traits.md`
(section on `[...]` after a trait name), next to the same rule for
projections. The accepted declaration and the Internal refusal are both
implementation gaps against that rule. A text scan of `std`, `src`, the
fixtures and the cached Syntax source found no `where` or supertrait
constraint that omits the arguments of a parameterized trait.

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

A `where` or supertrait constraint that names a parameterized trait without
all its positional arguments is refused as Source at the constraint, in every
declaration kind that carries constraints, whether or not anything projects
through it. No authored program reaches the Internal refusal of the
associated-member query.

Decision owner: signature admission (the rule is the spec's). Path: authored
bound -> admitted bound instance -> short projection lookup ->
associated-member query.

## Excluded

Default trait arguments and inferred trait arguments (no such feature exists);
projections through complete bounds, which the other scenarios of the harness
control.

## Completion

Reject fixtures cover the omitted arguments in a function `where` clause, an
impl `where` clause and a supertrait list, with and without a projection
through the constraint, in check, AOT and ORC, each located at the
constraint; a complete constraint and an omitted associated-type binding stay
accepted. The `open` scenario of `ShortProjectionBoundInstances` is rewritten
for the rule (its present expectation assumes the constraint stays admitted)
and passes; independent review.
