---
id: com-npmq
status: open
deps: []
links: []
created: 2026-12-02T09:24:18Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Retain static receiver projection evidence across member selection


## Contract and boundary

Apply [compatible exact premise evidence](../design/types-and-evidence.md#5-conformance-evidence)
and [combined where constraints](../../../spec/spec/02-type-system/06-generics.md#where-句)
when a callable operand projects a type from its own receiver. Static
Requirement and Provided lookup share this boundary. Retain the exact
receiver authority and a compatible associated equation from ranking to
the final call. The receiver projection is independent of the method's own
generic where clauses, whose Provided operand transport is
[com-k6io](com-k6io.md). Exclude unrelated lookups, nominal Self declaration
admission and new inference rules.

## Reproduction

With the optimized `6ee55e10` compiler from
`20261202T084139-self-host-a071bb`, this program rejects in check,
JIT and AOT emission with “type mismatch: no trait member matches these
arguments”. Reversing the receiver's two premises or combining them gives
check, emission and JIT success with output `55`. The Provided variant
removes the requirement and its implementation method and defines
`impl Projector { fn read(value: Item) -> Item { return value } }`.
It gives exactly the same results. The current com-k6io development candidate
also reproduces both mechanisms in check. Neither method has its own type
parameters or where clause.

```plew
use @Std/Io only { print }

trait Projector {
    type Item
    type Tag
    fn read(value: Item) -> I64
}

struct Reader {}

impl Reader as Projector {
    type Item = I64
    type Tag = Bool

    fn read(value: I64) -> I64 {
        return value
    }
}

fn exercise[R](reader: R) where R: Projector[Tag=Bool], R: Projector[Item=I64] {
    print(reader.read(value: 55))
}

fn main() {
    exercise(reader: <Reader />)
}
```

## Evidence and completion

Independent review traced open instance discovery to
[`selectStaticMemberMatch`](../../src/Codegen/Check/Bounds.pw), where
deduplication retains the first listed proof for ranking. The later exact
admission query may replace it with a different compatible proof without
checking that the saved operand evidence still describes it. The shared
[`readSignatureSelfProjection`](../../src/Codegen/Check/AuthoredTypes.pw)
reads the handed-in root; a root that asserts Tag may establish conformance
while supplying no Item equation. The reversed and combined controls show
why simply moving admission earlier or changing deduplication order is
insufficient.

- Prove the exact receiver instance and replay its compatible projection
  equations through one boundary used by both Requirement and Provided.
  Preserve the distinction between the receiver authority and supplemental
  equality evidence. An alternate derived path cannot supply facts for a
  direct opaque premise. Retain caller identity and scope; a genuinely
  ambiguous or incompatible proof must still reject.
- Confirm split, reverse and combined forms in check, native AOT and JIT,
  with exact value and wrong-operand controls, directly asserted versus
  derived evidence, and candidate isolation. Trace both consumers through
  saved argument types, constraint validation and Mono. Check that the
  projection-free route does not acquire per-receiver proof work.
- Check performance and obtain independent completion review. Do not close
  com-k6io until its candidate uses this verified receiver handoff.
