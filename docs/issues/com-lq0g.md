---
id: com-lq0g
status: open
deps: []
links: []
created: 2026-12-19T07:51:14Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [generics, associated-types, diagnostics]
---
# Interpret an implementation's Self in written existential types

## Divergence

Inside an implementation, a written `Self` names the implementing type (spec 07, concrete impl Self). In a written existential type it is read as the existential's own receiver instead, so spec 08's inherited-binding rule (decided where the `any` type is written, 08-traits.md around lines 186 and 203) is skipped or misreported. Found in the com-w8jx independent review; the d1ec32842 generation-1 compiler behaves the same.

With `trait Source[A] { type Item }` and `trait Pair[A, B]: Source[A, Item = I64] + Source[B, Item = String] {}`:
- `struct S {}`, `impl S { fn f(p: any Pair[Self, S]) {} }` is accepted; Self = S merges `Source[S]` with Item I64 and String, which spec 08 rejects.
- `impl[T] Box[T] { fn f(p: any Pair[Self, Box[I32]]) {} }` is accepted, while the same type written `any Pair[Box[T], Box[I32]]` is rejected as mergeable.
- `impl S { fn f(p: any Pair[Self, Self]) {} }` reports `Source[any Pair[Self, Self]]`: Self was replaced by the existential.

Cause: `checkExistentialBindingsWithOrigin` builds the bound interface with `receiver: admitted` (src/Codegen/ExistentialInterfaces.pw), and the admitted reader returns a term without a projection unchanged (src/SourceTypeUseAdmission.pw), while recipe admission grounds Self only for projected terms. The types-and-evidence.md sentence that a term without a projection is its own admitted term does not hold for an implementation's Self.

## Scope

Written existential types in implementation scopes (declaration and body uses): the written Self reads as the implementing type in the admitted term and in the existential's binding analysis; diagnostics name the written instance. Correct the design sentence.

## Excluded

Existential receivers in trait declarations, where Self is the abstract receiver.

## Completion

RED fixtures for the three shapes above; implementation; normal suite; independent review.

