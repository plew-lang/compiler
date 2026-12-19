---
id: com-mvsf
status: open
deps: []
links: []
created: 2026-12-19T10:13:18Z
type: bug
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics]
---
# Fix Internal error on an instance method call through a type-qualified trait view

## Divergence

`Number#Marker[I64].number()` and `Number#Marker.number()` (an instance requirement `fn number() -> I64` called through a type qualifier) end with "internal error: declaration function N Mid construction failed: missing semantic type" on every build checked (02debc4a6, f8220b3ca, pre-com-w8jx). A program must either be accepted with defined meaning or rejected as Source (spec 09 view selection; diagnostics.md: Internal is a compiler defect). Found in the third com-w8jx review. [com-4k31](com-4k31.md) tracks the `assoc fn` form through a type qualifier ("no matching method"); this instance-method form is a separate failure.

Repro: `trait Marker[T] { fn number() -> I64 }`, `struct Number {}`, `impl Number as Marker[I64] { fn number() -> I64 { return 42 } }`, `fn read() -> I64 { return Number#Marker[I64].number() }`.

## Scope

Decide from spec 09 whether an instance requirement is callable through a type qualifier; if not, a Source error at the call naming the missing receiver; if so, select and execute it. No Internal error reaches the user.

## Completion

RED fixture for the repro (bare and instance-qualified selector); normal suite; independent review.

