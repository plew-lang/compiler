---
id: com-0bfk
status: open
deps: []
links: []
created: 2027-01-01T10:18:09Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-ujmx
tags: [std, spec]
---
# Make std Hash inherit Eq as spec 08 declares



## Problem

Spec 08 (standard traits) declares `Hash: Eq`, the same shape as `Ord: Eq`.
`std/Hash.pw` declares `pub trait Hash` with no supertrait, while `std/Core.pw`
declares `pub trait Ord: Eq`. Code that needs both writes `where E: Hash, E: Eq`
(14 places in std on 2027-01-01), and a type may conform to `Hash` without `Eq`.

## Scope

The std declaration, the bounds that become redundant, and the `@[Hash]`
derive's handling of a type without `Eq`. `Eq` is in `Core` and `Hash` already
depends on `Core`, so no dependency edge is added. Whether the type
declarations of `Set` and `Dictionary` carry the bound is decided in
[com-n8s6](com-n8s6.md).

## Completion

`Hash` inherits `Eq`, a `Hash` conformance without `Eq` is rejected, and the
normal tests and the fixed point pass. If the owner prefers the current std
shape, spec 08 changes instead.
