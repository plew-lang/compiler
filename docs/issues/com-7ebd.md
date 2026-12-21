---
id: com-7ebd
status: open
deps: []
links: []
created: 2026-12-21T03:34:58Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-ujmx
tags: [frontend, generics]
---
# Parse and check where clauses on nominal type declarations


## Problem

Spec 05 admits where clauses on nominal declarations
(`struct MyStruct[T] where T: SomeTrait`), but `parseStructDecl`
(syntax/src/_.pw) reads no where clause: such a program fails with
"expected `val` in struct field declaration", a parse error for a
spec-admitted program instead of an Unimplemented diagnostic (com-6k7i
domain) or support.

## Scope

Decide with the spec whether the clause only restricts formation or also
supplies capabilities to members and fields (open question 3 in com-uyag;
after [com-n8s6](com-n8s6.md) each term has one conformance per trait
instance, so a member can read it from the term without carrying roots in
type identity). Until supported, report Unimplemented at the clause.

## Scenarios

Formation with a conforming and a non-conforming argument; a member using
the bound; enums and other nominal kinds; the Unimplemented diagnostic if
support is deferred.
