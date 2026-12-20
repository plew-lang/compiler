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

## Approach

Do not fit the fix to the surrounding code. Before changing anything, read
the design contracts for loop desugaring, protocol call selection, call
templates and projection normalization, and question both the implementation
and the design itself:

- The `for` loop has its own recorder (`recordProtocolCallTemplate`) that
  queries and selects the `Iterable` / `Iterator` proof itself and records
  only the proof, while an explicit `items.iterator()` goes through the
  ordinary member-call recording, which also records projection
  normalization evidence; the explicit form passes. First establish, by
  trace, where the obligation stays deferred and why the explicit call
  differs.
- Decide which owner should hold this responsibility. If the cause is that
  the same operation has two recorders (or that desugaring happens in a layer
  that cannot reuse the ordinary selection and evidence), the endpoint is one
  owner for the operation, not a normalization patch added to the parallel
  path. Check whether the layer that performs the desugaring is the right
  one.
- Treat the design documents as fallible too. Where they describe or imply
  the current split, verify that the split is justified; if the design is
  wrong or silent, stop and report with options, trade-offs and a
  recommendation instead of following it or improvising.
- A local fix is acceptable only if the investigation shows the defect is
  local to a shared consumer (for example witness grounding that should
  normalize itself) and the responsibilities are otherwise right; record that
  evidence here.

## Excluded

The written-type merge analysis (com-6k7i). Other loop forms over other
collections are covered only as far as they share the same owner.

## Completion

RED: run fixtures for `for` over `Array[G#Mk.Out]` and over an existential
element with a projection argument (distinct and merging inherited
instantiation), plus the calls of com-6k7i's run fixture
existential_inherited_binding_projection_merge (paramTotal,
projectionTotal); normal suite; independent review.

## Investigation

Trace (a traced build of 39325f216): the `for` loop records
`Iterable.iterator` and `Iterator.next` over `Array[G#Mk.Out]` with the
concrete witness selected at the source (`self=Array[G.Out]`,
`bind=G.Out`, no condition plan, no saved projection step). Instantiating the
body with `G = Key` grounds the receiver read through `groundTermForBody` to
`Array[I64]` (body reads close projections by selecting the exact proof of
the ground receiver), but `replaySelectedWitnessContext` grounds the
witness's binds and self by substitution only, leaving `Key#Mk.Out`;
`finishRetainedWitness` has no equation for it and returns Deferred
(`finish-witness deferred bind=Key.Out steps=0`).

The premise above that the explicit `items.iterator()` records a projection
normalization is wrong: it and `b.show()` are member lookups on a
concrete-headed receiver and record a Direct call without a static proof,
so no witness is replayed. The two recorders follow different source
semantics (protocol syntax keeps the canonical requirement and its proof,
body-checking section 5), so the desugaring layer is not the cause.

Rejected fix: grounding the replayed binds through `groundTermForBody`
makes every RED pass, but it closes `Key#Mk.Out` by a new selection inside a
retained witness. frontend-handoffs section 5 says recorded child proofs are
consumed in the caller's explicit environment and that missing equations
cannot be invented by a new selection, and the internal test
RetainedProofEquationContexts (childMissing, nestedMissing) fails with it
(suite 20261220T034750-test-063447: the only new failure). The change was
reverted.

## Open design decision

The design does not say where the equation for a projection that the
caller's environment exposes in a source-selected unconditional witness
binding (`G#Mk.Out` in `Array[T] as Iterable`, `T := G#Mk.Out`) is saved:

- A. At selection: every concrete witness selected under assumptions saves a
  prerequisite step for each projection in its binds (source `G#Mk.Out`,
  proof `G: Mk` assumed, output unknown) in its retained plan; replay grounds
  the prerequisite under the instance environment (`replayProjectionEquations`
  already handles an unknown output). Uniform for every replay consumer;
  costs a plan for every such witness and changes the selection owner.
- B. In the environment: the equation belongs to the caller's instance, so
  the consumer derives it from the environment's recorded constraint
  evidence (`InstanceEnvironment.constraints`, the concrete `Key: Mk` proof)
  and passes it as inherited normalizations to the witness replay. No new
  selection and no source change, but every replaying consumer must supply
  the environment equations, and the design must state that the instance
  environment owns them.

RED fixtures (kept on branch wip/com-lr5x, not on the work branch):
for_projection_element (`Array[G#Mk.Out]` with I64 and String outputs, and a
user `Bag[G#Mk.Out]` iterable) and the paramTotal/projectionTotal calls of
existential_inherited_binding_projection_merge; both fail with
"concrete declaration call retains an unresolved obligation" on bin/plewc of
9da5d16b5.
