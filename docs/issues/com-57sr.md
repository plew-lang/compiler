---
id: com-57sr
status: open
deps: []
links: []
created: 2026-12-19T07:51:23Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, associated-types, diagnostics]
---
# Reject an associated type binding written in a trait declaration

## Divergence

Spec 08 (08-traits.md around line 139) has traits declare an associated type as `type Name` and implementations bind it with `type Name = ConcreteType`; it defines no trait-side default. `trait T { type A = NoSuchType }` is accepted with no diagnostic, even with an unknown name, and `impl S as T {}` is then accepted without binding `A`. Found in the com-w8jx independent review and reproduced on f8220b3ca.

## Scope

A binding form in a trait declaration is a Source error at the written binding (or, if the specification is to admit defaults, that is a specification decision raised first). Unknown names inside it are not silently accepted.

## Excluded

Adding associated type defaults to the language.

## Completion

RED fixtures (trait-side binding with known and unknown names, conformance that omits the binding); implementation; normal suite; independent review.

