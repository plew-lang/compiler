---
id: com-sc6a
status: open
deps: [com-n8s6, com-uyag]
links: []
created: 2026-12-21T03:34:58Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend, projection]
---
# Keep projections reached through trait-to-trait edges abstract in generic bodies


## Contract

[com-n8s6](com-n8s6.md) decision 5: in a generic body, a projection whose
conformance is only derived through a trait-to-trait edge (`T#R.Item` under
`T: P` with `impl P as R { type Item = I64 }`) is not reduced to the edge's
output; it stays an abstract projection with the bounds R declares for
`Item`. An associated binding in the bound (`where T: R[Item = I64]`) fixes
it, checked at the call site. Concrete receivers still reduce through their
own (term-determined) conformance.

## Evidence

`fn viaP[T](a: T) -> I64 where T: P { return a.item() }` with the edge above
is accepted at 80e321ee9; with `extension E { impl K as R { type Item = Bool
... } }`, `viaP(a: k#E)` returns the edge's 7 (after com-rov3 / com-uyag the
term's witness would return a Bool into an I64 result).

## Scenarios

`viaP` above rejected at declaration (result type); `-> T#R.Item` accepted;
`where T: P, T: R[Item = I64]` accepted and `viaP(k)` runs; `viaP(k#E)`
rejected at the call site; members declared on R's `Item` bounds usable in
the body; supertrait and direct-bound projections (not through an edge)
unchanged; inventory existing fixtures that rely on edge reduction.

## Prerequisites

com-n8s6, com-uyag (projection contract).
