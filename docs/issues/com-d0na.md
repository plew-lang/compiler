---
id: com-d0na
status: open
deps: [com-n8s6, com-eetl]
links: []
created: 2026-12-21T03:34:58Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend]
---
# Reject extension views on type-parameter values in generic bodies and infer T from a T#E parameter


## Contract

[com-n8s6](com-n8s6.md) decision 6: inside a generic body, `#Ext` and `#!Ext`
are rejected on a value or type whose type is a type parameter (or contains
one as the viewed subject); `#!E` is allowed only to remove an extension the
signature declares (`x: T#E`). Trait views `#P` stay allowed. Inference
matches an argument `K#E` (set containing E) against `T#E` as `T := K`; an
argument without E is a type mismatch.

## Evidence (bin/plewc at 80e321ee9)

- `extension E { impl B as A }` (a=1), `extension F { impl K as A }` (a=2),
  `h[T: B](x: T) = x#E.a()`: `h(x: k#F)` compiles and prints 1, although
  the formed set `{E, F}` collides (written directly it is rejected). The
  per-view-set cycle check has the same blind spot.
- `fn f[T](x: T#E) -> I64 where T: P { return x.e() }` with
  `extension E { impl P { fn e() } }`: `f(x: k#E)` fails with "cannot infer
  all type arguments".

## Scenarios

`h` rejected at declaration; `h[T: B](x: T#E)` accepted and `h(x: k#F#E)`
rejected at the call site (collision) while `h(x: k#E)` runs; `f(x: k#E)`
infers `T := K` (check a body returning `T` or `Set[T]`); `f(x: k)` is a
type mismatch; `#!E` on `x: T#E` accepted, on `x: T` rejected; `x#P` in a
body still accepted; cycle formation through a body is now unreachable
(the set is always formed at a concrete site).

## Prerequisites

com-n8s6, com-eetl (design, deliverable 3).
