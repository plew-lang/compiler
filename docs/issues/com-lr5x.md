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
tags: [frontend, generics, projection]
---
# Fix the unresolved obligation on a for loop over an array whose element type is a projection


## Defect

A generic body iterates with `for` over an `Array` whose element type is an
associated projection of a type parameter. When the body is instantiated with
a concrete type that determines the projection, the loop fails with
"concrete declaration call retains an unresolved obligation" (unclassified,
reported at the `for` line, Obligations.pw `checkRecordedMemberObligations`).
Reproduced on the fixed-point compilers of 02729111a and 02debc4a6 and on the
com-6k7i candidate, so it predates com-6k7i.

```plew
use @Std/Io only { print }
trait Mk { type Out }
struct Key {}
pub impl Key { factory }
pub impl Key as Mk { type Out = I64 }
fn total[G](key: G, items: Array[G#Mk.Out]) -> U64 where G: Mk {
    mut val t: U64 = 0
    for item in items { t += 1 }   // error here
    return t
}
fn main() {
    val xs: Array[I64] = [3]
    print(total(key: <Key />, items: xs))   // expected 1
}
```

First found while adding the com-6k7i B2 run fixture through
`Array[any Same[T, G#Mk.Out]]`; the existential, its inherited parents and
the member call are incidental. The same failure appears with
`Array[Box[G#Mk.Out]]`, `Array[any Same[G#Mk.Out]]` (no inheritance), and
both the distinct (`Same[I32, I64]`) and the merging (`Same[I64, I64]`)
instantiation of the inherited `Same[A, B]`.

Controls that pass on the same candidate: the explicit protocol calls
`mut val it = items.iterator()` and `it.next()` in the same body; `for` over
`Array[V]` with a plain type parameter; `for` over
`Array[any Same[T, T]]` / `Array[any Same[T]]`; indexing `items[0]`.
The difference is therefore in the obligations the `for` desugaring records
(the `Iterable` / `Iterator` selection over a receiver whose argument is a
projection), not in projection closure of ordinary calls.

## Scope

Find the owner that records the `for` loop's protocol obligations with a
receiver or associated term that stays unnormalized after instantiation
(for example the iterator type derived from `Array[G#Mk.Out]`), and close it
through the same projection normalization ordinary calls use, so that every
concrete instantiation completes.

## Excluded

The written-type merge analysis (com-6k7i). Other loop forms over other
collections are covered only as far as they share the same owner.

## Completion

RED: run fixtures for `for` over `Array[G#Mk.Out]` and over an existential
element with a projection argument (distinct and merging inherited
instantiation), plus the calls of com-6k7i's run fixture
existential_inherited_binding_projection_merge (paramTotal,
projectionTotal); normal suite; independent review.
