---
id: com-lr5x
status: open
deps: []
links: []
created: 2026-12-19T13:08:35Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics, existential]
---
# Fix the unresolved obligation on a member call through an inherited existential whose argument is a projection


## Defect

A generic body calls a member of a written `any` type that inherits two
instances of one parent, one of whose arguments is a projection. When the
body is instantiated with a concrete type that determines the projection,
the call fails with "concrete declaration call retains an unresolved
obligation" (unclassified, reported at the call). The written type is valid
(spec 08) and the same call through `any Same[I32, I64]` written directly
works. Reproduced on the fixed-point compilers of 02729111a and 02debc4a6, so
it predates com-6k7i; found while adding the com-6k7i B2 run fixture.

```plew
use @Std/Io only { print }
trait Source[A] { type Item }
trait Same[A, B]: Source[A, Item = I64] + Source[B, Item = I64] { fn own() -> I64 }
trait Mk { type Out }
struct Key {}
pub impl Key { factory }
pub impl Key as Mk { type Out = I64 }
struct Echo { pub val value: I64 }
pub impl Echo { factory }
pub impl Echo as Source[I64] { type Item = I64 }
pub impl Echo as Source[I32] { type Item = I64 }
pub impl Echo as Same[I32, I64] { fn own() -> I64 { return self.value } }
fn total[T, G](key: G, items: Array[any Same[T, G#Mk.Out]]) -> I64 where G: Mk {
    mut val t: I64 = 0
    for item in items { t += item.own() }   // error here
    return t
}
fn main() {
    val xs: Array[any Same[I32, I64]] = [<Echo value=3 />]
    print(total(key: <Key />, items: xs))   // expected 3
}
```

Controls that pass: `any Shape[G#Mk.Out]` (no inheritance), `any Sub[G#Mk.Out]`
with one inherited parent, and `any Same[T, U]` instantiated with
`T = U = I32` (existential_inherited_binding_generic_merge). The instances
merging after instantiation (`T = I64`, `Same[I64, I64]`) fails the same
way.

## Scope

Find the owner that leaves the instantiated bound interface or its witness
obligation with an unnormalized concrete projection (likely the ancestor
arguments of the bound interface after substitution) and normalize it there;
both the distinct and the merging instantiation work.

## Excluded

The written-type merge analysis (com-6k7i).

## Completion

RED: run fixtures for the distinct and the merging instantiation above, and
the calls of com-6k7i's run fixture
existential_inherited_binding_projection_merge (paramTotal, projectionTotal);
normal suite; independent review.
