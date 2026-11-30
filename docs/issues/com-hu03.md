---
id: com-hu03
status: open
deps: []
links: []
created: 2026-11-30T10:23:48Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-ucze
tags: [frontend, generics, verification]
---
# Preserve nominal construction context for nested closure fields


## Contract and scope

Carry an already determined nominal instance through an unnamed factory call
and into contextual checking of its fields. Match from the available expected
type and the selected declaration, as required by
[contextual typing](../design/body-checking.md) and
[authored construction](../design/types-and-evidence.md#authored-construction-heads).
Do not change overload disambiguation, infer from later sibling attributes,
or revive downstream lookup. This is a direct-call issue as well as a trait
requirement control. The forward sibling question remains [com-pxja](com-pxja.md).

## Reproduction

```plew
struct Box[Fixed, Item] {
    val apply: Fixed
    val item: Item
}

fn take(box: Box[fn(number: I64) -> I64, Bool]) -> I64 {
    return 1I64
}

fn check() -> I64 {
    return take(box: <Box apply=fn(number) { return number } item=true />)
}

fn main() {}
```

Fixed carrier `599743c221ff` and occurrence-recipe candidate `2bc83f7ca086`
both refuse this shape at the closure parameter with `cannot infer closure
parameter type`. Both accept a fully explicit
`<Box[fn(number: I64) -> I64, Bool] … />`, an omitted head
`<apply=… item=true />`, and the original `<Box … />` through a local binding
annotated with the same instance. A separate requirement
`Process[Fixed].test[Item](box: Box[Fixed, Item], item: Item)` also fails with
an inferred nominal head and accepts its fully explicit control. An explicit
incompatible closure parameter is refused. These are frontend check results.

## Completion

Trace the first loss of the known field expectation in ordinary selection and
compare the equivalent requirement path before choosing the repair. Preserve the
stated controls, add check/AOT/JIT coverage with a call that executes the closure,
and test an incompatible fixed input, partial nominal inference and truly
ambiguous expectations. The selected plan must retain the exact nominal
instance and field contract through final consumption. Confirm the independent
review, fixed-point/performance and relevant parent gates before closing.
