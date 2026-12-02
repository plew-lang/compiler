---
id: com-npmq
status: closed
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

## Implementation checkpoint

The candidate admits a projected static member's exact receiver path before
using it to interpret operand recipes. An admission refusal retains the
discovery shape for applicability only and is returned if the candidate
wins. This preserves ambiguity with another applicable member. An
intermediate version incorrectly accepted the new ambiguous overload
fixture; the prior and corrected candidates both reject it at the call.

Requirement and Provided readers share supplemental receiver projection
lookup. It is usable only within the selected source path. Selection saves
the equation and its proof separately from receiver admission, with
Requirement dispatch retaining the exact requirement scope. An
equation-only call also receives a validated plan. Prepared readers
consume the saved evidence; an incompatible or foreign requirement
receipt is refused. Nonprojected candidates make no new proof query.

Development check and JIT confirm split, reverse and combined forms in
both dispatch paths, including cases using one associated type in the
operand and another in the result. A derived-only source succeeds;
direct opaque plus unrelated derived evidence rejects on both paths.
A 96-result check/AOT/JIT matrix and the 24-entry native component
passed before expanding the in-repo fixture with these contrasts. For
the native component, two existing internal probes were adapted from
the obsolete Optional result to ContextualCallResultPreparation.
Their success/incompatible assertions still apply; a Refused result
fails the probe. Final optimized verification and performance are
pending.

## Completion

The final optimized `0a45c9eb` compiler reached a third-generation fixed
point with immutable inputs in `20261202T095026-self-host-fbb611`.
Samples were 8.855189, 8.327790 and 8.323248 s (median 8.327790 s,
within the 8.5 s limit). The six-pair same-input comparison against
`6ee55e10` measured a +3.838 ms paired median, with three faster and
three slower pairs and byte-identical LLVM.

The formal matrix has 98 standard results and one explicit lazy
unused-body control, all as expected. The unused ambiguous example
rejects in check and AOT emission and JIT succeeds without entering
that body, as with the baseline. Both distinct argument/result and
contextual result controls execute with the expected values. The
24-entry native component compiles, links and exits zero with empty
output and unchanged inputs. The independent final review verified
the receiver/path and scope distinction, refusal ordering, handoff
to the prepared plan and matching signature mode for equation-only
reads. See
[validation evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/static-receiver-evidence.json).

The remaining generic nested-call operand context is independent of
receiver election and reproduces with a free function. It is assigned
to [com-hqnc](com-hqnc.md) and blocks the final Provided check
[com-k6io](com-k6io.md).
