---
id: com-kq6m
status: open
deps: []
links: []
created: 2026-12-13T04:52:26Z
type: bug
priority: 1
assignee: Koji Murata
tags: [frontend, ownership, generics]
---
# Refuse inferred arrays and anonymous records that hold a unique value


## Problem

The compiler accepts an array or an anonymous record that holds a `unique`
value when the container type is inferred. [spec/03](../../../spec/spec/01-basics/03-values.md)
makes forming an anonymous record with a unique value a compile error, and
[spec/06](../../../spec/spec/02-type-system/06-generics.md) lets an ordinary
`[T]` binder, which is how [spec/02](../../../spec/spec/01-basics/02-basic-types.md)
and the standard library declare `Array[T]`, accept copyable types only.

At compiler `b51b28f19`, with

```plew
use @Std/Io only { print }
unique struct File { pub val fd: I64  deinit { print(self.fd) } }
pub impl File { factory }
fn take[T](xs: Array[T]) {}
```

each of these bodies of `main` compiles:

| Body | Result |
|---|---|
| `val xs = [<File fd=1 />]` | accepted |
| `val xs = [<File fd=1 />]  val ys = xs` | accepted; the array of unique values is copied |
| `mut val xs = [<File fd=1 />]  xs.append(<File fd=2 />)` | accepted |
| `take(xs: [<File fd=1 />])` | accepted; `T` is inferred as the unique type |
| `val pair = (a: <File fd=1 />, b: 1I64)` | accepted |
| `val xs = [(a: <File fd=1 />, b: 1I64)]` | accepted |
| `val xs = [<File fd=1 />]  val f = xs[0]` | `internal error: declaration function 1 ownership verification failed: partial move`, Unclassified |

The same types are refused when written: `Array[File]` by
`checkArrayElemsNotUnique`, and a written record through the synthesized struct
([com-gqgo](com-gqgo.md)). `checkArrayElemsNotUnique` reads
`monoWork.arrayElems`, a monomorphization work list that lowering fills from
written `Array[E]` types, so an element type that only inference produces is
never checked. The body check `checkSourceGenericUniqueArguments` exempts
`Array` to avoid temporary inference terms and does not look at record terms.
An inferred `Box[File]` or `Optional[File]` is refused by that body check.

Found while preparing the unique containment slice of
[com-yeua](com-yeua.md).

## Guarantee and Scope

A program that forms an `Array` whose element type is unique, or an anonymous
record that holds a unique value directly or transitively, is refused whether
the type is written or inferred. The refusal names the array or record rule,
points at the expression or binding that forms the value, and is a source
rejection under the retained proof of the body that forms it. The final
recorded type decides: an array literal whose unique elements are boxed into
`Array[any P]` stays accepted
([any_array_unique_concrete](../../tests/fixtures/run/any_array_unique_concrete.pw)).
The element read above ends as that source rejection, not as an internal error.

## Excluded

Written type uses ([com-gqgo](com-gqgo.md) and the type-use slice of com-yeua),
capability markers and `Optional[allowunique T]` ([met-b2la](met-b2la.md)), and
unique values behind `Ref` handles.

## Repair Design

**Design comes first.** This is not a missing check to add beside the existing
ones: the place where a unique value in a container is decided has to be
settled from the design before any test or code changes. The first deliverable
of this task is that design, written here and in the design documents it
amends, and reviewed. A point the design documents do not decide is raised as
a design question with its options; it is not settled inside the repair.

Three unrelated mechanisms refuse a unique value in a container today, and
none is the one the design names:

- `checkArrayElemsNotUnique` scans `monoWork.arrayElems`, a monomorphization
  work list of written `Array[E]` types.
- `checkSourceGenericUniqueArguments` walks every recorded type term of a body
  after the fact and refuses an applied type with a unique argument, with
  `Array` exempted. It neither reads the binder's declared range nor points at
  the instantiation ("used as one somewhere").
- A record is refused only because the field-contagion check rejects the struct
  that lowering synthesizes for it ([com-gqgo](com-gqgo.md)).

[Capability contracts](../design/types-and-evidence.md#capability-and-conditional-selection-contracts)
make declaration checking publish the allowed capability range of each binder,
and [capability discharge](../design/generics.md#capability-discharge-and-witness-admission)
makes the instantiation consume that saved contract, without rewalking and
without a second source diagnostic. Under that contract `Array[T]` is an
ordinary copyable-only binder with no exemption, and the same discharge covers
written and inferred arguments.

Questions the design step answers:

1. Which producer publishes the capability range of a binder, and what the
   saved contract holds, for `Array` and for user generics alike.
2. Which recorded fact of an inferred expression is the instantiation that
   discharges the range, so that temporary inference terms are not refused and
   the diagnostic points at the formation.
3. Where the anonymous-record rule is decided: a formation rule of the record
   type, or the capability of a structural aggregate.
4. Which of the three mechanisms above are removed, and what replaces the
   fail-closed role each one has today.
5. How the written-type refusals ([com-gqgo](com-gqgo.md), the unique
   containment slice of [com-yeua](com-yeua.md)) take their receipt from the
   same producer. Both wait for this decision.

## Completion

1. Answer the design questions above from spec and design, record the adopted
   design and the paths it removes, and obtain an independent review of the
   design before RED. Stop and ask when a question cannot be derived.
2. Establish RED with reject fixtures for each accepted row and the internal
   error row. Write the fixtures without the `deinit` of the reproduction
   above, so that a later rule about where a destructor is declared cannot
   become their refusal reason.
3. Check whether the compiler, the standard library or existing fixtures rely
   on the accepted forms before changing acceptance, and record each one found.
4. Implement the adopted design and remove the mechanisms it replaces. Run the
   normal suite and the self-host fixed point, and obtain an independent
   review.
