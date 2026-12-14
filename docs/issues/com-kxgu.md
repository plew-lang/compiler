---
id: com-kxgu
status: open
deps: []
links: []
created: 2026-12-14T00:13:36Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics]
---
# Keep the member candidate when a constructor argument holds a contextual member call


## Problem

`tests/fixtures/run/member_nested_constructor_context.pw` (golden `1 2 3 4`) is
refused at line 13 with "no matching method for this argument list": the call
`marker.accept(value: <Pair first=3I64 second=marker.produce() />, sample: <Optional.Some v=true />)`,
a member call whose argument is a constructor that contains another member
call. First failing commit `8bec52729` (2026-11-28, "Preserve rigid caller
substitutions through contextual result inference", met-wxn1); the adjacent
`83c790a0d` passes. The commit changed neither the fixture nor any rule that
makes the program invalid. The only issue that names the fixture is the closed
met-qo60.

The internal harness `tests/compiler/frontend/PreparedMemberInference.pw`
(registered by com-lcu9) aborts on the same call; its other five controls pass
when that one line is left out.

## Guarantee and Scope

A member call keeps its candidate when an argument is a constructor whose field
is itself a member call that needs the contextual result: the nested call's
result binder is solved from the constructor field, not treated as a rigid
caller substitution of the outer call.

Decision owner: contextual result inference for member calls. Path: outer
member candidate -> argument constructor context -> nested member call result
-> candidate selection.

## Excluded

Constructor arguments without a nested member call and nested calls whose
result is fixed by an annotation; the other fixtures that fail with the same
message for causes their own issues name (com-4k31, com-3jtd, com-bfvd).

## Completion

The run fixture prints its golden in AOT and ORC; `PreparedMemberInference`
passes; the rigid-substitution controls of met-wxn1 keep their results;
`./validate test`; independent review.
