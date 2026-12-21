---
id: com-rov3
status: open
deps: [com-n8s6, com-eetl]
links: []
created: 2026-12-21T03:34:58Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend]
---
# Resolve a viewed type conformance through its extension override and reject colliding extensions where a view set forms


## Contract

[com-n8s6](com-n8s6.md) decisions 3 and 4 for concrete terms: a view-carrying
term's conformance to a trait instance is the one its extension overrides
(at most one extension provides it), otherwise its bare conformance; a view
set in which two extensions provide the same conformance is rejected where
the set is formed (value view, type annotation, signature, generic argument),
like the per-view-set cycle check.

## Evidence (bin/plewc at 80e321ee9)

`trait B {}`, `trait A { fn a() -> I64 }`, `impl B as A` (a=1), `K: B`,
`extension E { impl K as A }` (a=2):

- `k#E.a()` gives 2 (expected);
- `g[T: A](x: k#E)` is rejected as "ambiguous conformance" (expected 2);
- `viaP[T: P, T: R[Item = I64]](k#E)` with an override `Item = Bool` is
  rejected as "ambiguous conformance" at the trait declaration line
  (expected: the call site rejects `Item = Bool` against `Item = I64`).

`extension E { impl B as A }` (a=1), `extension F { impl K as A }` (a=2):
`k#F#E.a()` is rejected (expected; keep), naming both extensions.

## Scenarios

The three cases above; an override of a direct conformance; an override
inside a container argument (`Set[K#E]` hashes with E everywhere); collision
detected for every formation site listed in spec 09; no change for terms
without extensions. The generic-body side (`f[T: B](k#E)` must give 2) is
the instantiation contract of com-uyag, implemented in com-fmbo.

## Prerequisites

com-n8s6, com-eetl (design, deliverable 2).
