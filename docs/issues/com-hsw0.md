---
id: com-hsw0
status: open
deps: []
links: []
created: 2026-12-18T14:46:12Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [existential, associated-types]
---
# Require and admit inherited associated bindings when forming any types


## Decision

User decision 2026-12-18 (option A, recorded in spec 08 "形成の条件" at spec
7c85baf): forming `any P` binds every associated type P inherits, not only
P's own. A parent associated type not fixed by an inheritance edge is bound in
P's brackets (`any L[Item = I64]` for `trait L: Source[I32]`); one fixed by an
edge (`trait N: Source[I32, Item = I64]`) needs no binding, and a written one
joins the merged-binding rule (provably equal or an error). A name that does
not select one associated type (same-named unfixed members of distinct parent
instances) is an ambiguous binding and an error, following the language's
"ambiguity is an error" principle; no qualified binding syntax is added. Rust
`dyn` follows the same requirement (supertrait associated types must be
specified and may be written in the subtrait's brackets). Rejected option B
(only P's own associated types) leaves inherited outputs erased inside the
box, against "only `Self` stays erased".

## Current divergence (bin/plewc at compiler 4326a2645)

- `any L` with `trait L: Source[I32] {}` is accepted with `Item` unbound;
  `anyBindingEnv` (`Codegen/Existentials.pw`) and formation check only P's
  own associated types.
- `any L[Item = I64]` is accepted, but whether the binding reaches the
  inherited instance is not established.
- `trait L2: Source[I32, Item = Out] { type Out }`,
  `trait M: L2 + Source[I32, Item = I64] {}`, `any M[Out = I64]` is valid
  but rejected by the merged-binding check of [com-6k7i](com-6k7i.md): the
  root bound built by `existentialRequirementBound` carries only `M`'s own
  bindings, so `Out` stays a projection and the two `Item` equations are not
  proven equal. Moved here from com-6k7i's independent review.

## Scope

- Formation rejects an `any P` that leaves an inherited associated type
  unbound, at the written type, as `Source` through the owned type-use
  admission.
- Bindings of inherited associated types written in P's brackets are
  admitted, reach the bound interface root, and serve as proof in the merged
  binding check; an ambiguous name is a `Source` error.
- Member reads through such an `any` use the bound inherited outputs.
- Fixtures: reject `any L`, the ambiguous name, and an unequal written
  binding over an edge-fixed member; run `any L[Item = I64]` with a member
  returning `Item`, `any N`, and `any M[Out = I64]`.
- Audit existing fixtures and compiler sources that form `any` over traits
  with unbound inherited associated types.

## Excluded

Qualified binding syntax for same-named inherited members; the merged-binding
rule itself ([com-6k7i](com-6k7i.md)).

## Completion

RED fixtures above; implementation; normal suite; independent review.
