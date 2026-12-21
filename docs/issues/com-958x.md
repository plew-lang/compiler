---
id: com-958x
status: open
deps: [com-n8s6, com-eetl]
links: []
created: 2026-12-21T03:34:58Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend, diagnostics]
---
# Reject competing conformance paths at declaration time


## Contract

[com-n8s6](com-n8s6.md) decisions 1 and 2: competing conformance paths of one
type to one complete trait instance are rejected at declaration time, in the
type's owning module for bare paths and at the extension for paths inside
one extension bundle (bare edges plus that bundle, like the per-bundle cycle
check in spec 09). No use site resolves a bare path conflict any more.

## Evidence (bin/plewc at 80e321ee9, probes recorded in com-uyag)

- `S: P`, `S: Q`, `impl P as R`, `impl Q as R`: declarations accepted;
  `viaP` / `viaQ` answer differently, `needR(S)` ambiguous at the use.
- `impl P as R` (r=1), `impl K as P`, `impl K as R` (r=2): accepted;
  `need(K)` ambiguous, `need(K#P)` gives 1, `need(K#R)` rejected.
- `impl[T] Box[T] as R`, `impl P as R`, `impl Box[Key] as P`: accepted;
  bare `Box[Key].r()` silently picks the direct impl.
- `trait P { fn get() where Self: Q }`, `impl P as Q`, `impl R as Q`, `S: R`,
  `S: P`: rejected only after instantiation (first-concrete re-admission).

## Scenarios

Each shape above becomes a declaration error at the type's owner, naming the
two paths; the same shapes inside one extension are rejected at the
extension; one-path programs (direct only, one edge, an edge plus an
unrelated trait) stay accepted; conditional / generic overlaps
(`impl[T] Box[T] as R` with `Box[Key]: P`) use the conservative structural
check; an upstream bare edge that creates a conflict for a downstream type is
reported at the downstream owner. Check the standard library and the compiler sources under the new rule (spec 11 makes the core `impl Iterator as Iterable` a bare edge, so a type that is both an `Iterator` and directly `Iterable` now conflicts). Inventory fixtures that expect use-site
path ambiguity or `#P` path selection and update them with the spec section.

## Prerequisites

com-n8s6 (spec text), com-eetl (design, deliverable 1). Removing use-site path ambiguity and
`checkFirstConcreteSourcePath` is coordinated with com-uyag's inventory.
