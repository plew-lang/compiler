---
id: com-7gpq
status: open
deps: []
links: []
created: 2026-12-19T08:01:15Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, associated-types, diagnostics]
---
# Reject a conformance that leaves a required associated type unbound

## Divergence

Spec 08 has a conformance witness every requirement of the trait, and lists associated types among the requirements (08-traits.md lines 3 and 59); the implementation binds each one (line 139, `type Name = ConcreteType`). Method requirements are checked at the implementation ("incomplete trait conformance: a requirement is not witnessed"), but an unbound associated type without a constraint is not. Reproduced on f8220b3ca; split from the com-w8jx review finding recorded in com-57sr.

| Program (after `trait T { type A }`, `struct S {}`) | Today | Expected |
|---|---|---|
| `impl S as T {}` | accepted | Source error at the implementation naming `A` |
| `impl S as T {}` and `fn g[X](x: X) where X: T {}` called with `<S />` | accepted | same error at the implementation |
| `trait T { type A; fn get() -> A }`, `impl S as T { fn get() -> I32 {...} }` | Internal "selected conformance lost its declared associated binding" at the implementation | the unbound-associated-type Source error |
| any later projection `S#T.A` | Internal error above | the implementation's Source error only |
| `trait R {}`, `trait T { type A: R }`, `impl S as T {}` | "associated type required by a trait constraint is not bound" | keep rejecting; one message for both constrained and unconstrained |
| inherited: `trait U: T {}`, `impl S as T {}`, `impl S as U {}` | accepted | the error on the implementation of `T` |

## Decision owner and path

Conformance completeness is decided where requirement witnesses are checked (src/Frontend.pw around the "each `impl Type as Trait` must be witnessed" check). Associated types join that check, so the Internal guard in src/Codegen/Mono/Ground.pw ("selected conformance lost its declared associated binding") stays unreachable from source input, and the constrained-type message in src/Codegen/Check/Bounds.pw is no longer the first detector of a missing binding. Unused conformances are checked too.

## Excluded

Associated type defaults (not in the language); parsing of the binding form itself (com-57sr).

## Completion

RED reject fixtures for the rows above (Source classified, at the implementation); existing `associated_*` reject fixtures keep their results or are updated with reasons; normal suite; independent review.

