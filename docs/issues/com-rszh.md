---
id: com-rszh
status: open
deps: [com-kq6m, com-6k7i]
links: []
created: 2026-12-17T16:43:17Z
type: bug
priority: 1
assignee: Koji Murata
tags: [frontend, ownership, generics]
---
# Refuse a unique type inferred for an ordinary generic binder

## Problem

[spec/06](../../../spec/spec/02-type-system/06-generics.md#型引数の能力マーカーunique--allowunique--sendable)
lets an ordinary `[T]` binder accept copyable types only. When the type
argument is inferred and the binder's use forms no container, the compiler
accepts a unique argument. At compiler `b51b28f19`, with

```plew
unique struct File { pub val fd: I64 }
pub impl File { factory }
fn id[T](x: T) -> T { return x }
fn main() { val f = id(x: <File fd=1 />) }
```

the program compiles. The body check `checkSourceGenericUniqueArguments`
refuses only applied type terms with a unique argument (`Box[File]`), and a
bare binder instantiation records no such term. Found while probing the scope
of [com-kq6m](com-kq6m.md); same root: an inferred type argument is not
discharged against its binder's range.

## Guarantee and Scope

A call or construction whose inferred type argument for an ordinary binder is
unique is refused at that call, through the discharge point com-kq6m's design
selects for binder ranges, as a source rejection of the body that forms it.
Cover generic functions, methods and associated functions, with the argument
inferred from arguments and from the expected result, and nominal
constructions (`<Box value=... />`, enum variants), whose aggregate fact
discharges the declaration's binders.

Ranges are those com-kq6m publishes. The pre-migration `@Std/Core` reference
surface is `AllowUnique` (user decision 2026-12-18), so `Ref[File]`
construction, methods and intrinsics stay accepted. A binder that the spec
declares `[allowunique T]` but that stays `Copyable` until met-b2la
(`Optional`, `Result`, ...) refuses a unique argument in the `Unimplemented`
domain ([com-6k7i](com-6k7i.md)), naming met-b2la; `optional_unique` moves from
the reject fixtures to that domain's registration. An ordinary binder (`[T]`
in the spec too) refuses it as Source.

A binder that forms a container from such an argument is the same shape: at
compiler `6ecd45179`, `fn g[T](x: T) { val xs = [x] }` called as
`g(x: <File fd=1 />)` ends in an internal Mid verification error
(Unclassified; the `b51b28f19` compiler too). The body is checked abstractly
against `T`'s `Copyable` range, so the refusal belongs at this call
(com-kq6m review).

`termProvenCopyable` (`SourceContainerFailures.pw`) treats an out-of-range
term as copyable; when this task extends the check, make that an internal
error (com-kq6m review).

When this task lands, remove `checkSourceGenericUniqueArguments` and the
`checkGenericOwnership` flag: the formation discharges cover their globals.

## Excluded

Capability markers ([met-b2la](met-b2la.md)); containers and records, owned by
com-kq6m; written type arguments (com-gqgo, com-yeua's type-use slice).

## Completion

Follow com-kq6m's adopted design; RED with reject fixtures for each shape;
implement through the same discharge; normal suite and independent review.

