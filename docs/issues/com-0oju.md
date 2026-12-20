---
id: com-0oju
status: open
deps: [com-5tql]
links: []
created: 2026-12-20T02:19:54Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, types, ownership]
---
# Include parameter passing modes in function type identity



## Divergence

Spec 06 (`02-type-system/06-generics.md`, ownership modes) includes the
ownership mode of each parameter and of `self` in function type identity and
admits no implicit conversion between modes. The compiler ignores parameter
modes when it compares function types:

```plew
fn main() {
    val f: fn(x: I32) = fn(x: I32) { }
    val g: fn(x: inout I32) = f        // accepted; must be rejected
}
```

`fn take(f: fn(x: inout I32)) {}` called with `take(f: fn(x: I32) { })` is
accepted too, and so is the written existential
`any P[I32, I32]` for `trait P[A, B]: Source[A, Item = fn(x: inout I32)] +
Source[B, Item = fn(x: I32)]`, whose merged bindings are then treated as equal
(com-6k7i merge analysis, found in its independent review). Same root as
[com-5tql](com-5tql.md): the finalized function `TypeRef` has no mode vector,
so neither identity nor calls can see the declared modes.

## Scope

Once com-5tql carries the modes on the finalized function type, every
function-type identity and compatibility judgement (assignment and argument
compatibility, structural relations, existential binding equality, overload
distinctness) compares them, and a mismatch is a Source error at the use.

## Excluded

Running closures with their declared modes (com-5tql).

## Completion

RED fixtures: the assignment, argument and existential-binding cases above as
rejects, with same-mode controls accepted; normal suite; independent review.
