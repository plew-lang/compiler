---
id: com-2yen
status: open
deps: []
links: []
created: 2026-11-30T12:34:20Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Prepare concrete inherited projection evidence before reading witness signatures


## Contract and boundary

[Selected projection evidence](../design/types-and-evidence.md#associated-member-selection)
must be ready at the authored signature reader. A dependency originating in
a witness parameter/result may be a different conformance than the one whose
witness is being compared. Prepare the exact retained dependency before
reading it. No ambient re-selection, fallback from Child to an unrelated
Parent, or proof-reader permission to silently publish missing evidence.

## Reproduction

```plew
trait Parent { type Output }
trait Child: Parent {}
struct Leaf {}
impl Leaf as Parent { type Output = I64 }
impl Leaf as Child {}
trait Process { fn project(value: I64) -> I64 }
struct Processor {}
impl Processor as Process {
    fn project(value: Leaf#Child.Output, unused: Bool = false) -> I64 {
        return value
    }
}
fn main() {}
```

The fixed `ac935348` carrier refuses the witness. The com-vbzz retained-slot
candidate reaches its authored reader and refuses with `supertrait edge has no
retained declaration evidence` at `impl Leaf as Child`. The same candidate
accepts the form with just its implementation selector changed to
`Leaf#Parent.Output`. No call is required to reproduce the source failure.
With the default parameter removed the candidate reaches a later
`associated type ... not bound` diagnostic on the same written type. Keep
that as a second differential and trace its producer independently.

## Completion

Trace the retained Child-to-Parent prerequisite producer against early
callable-form selection and ordinary authored signature admission. Use
the current conformance proof path and prepare only dependencies established
by the selected authored operation; preserve valid generated/inter-trait
conformances and explicitly check cycles and unready/error outcomes.
Cover the Child and Parent controls in both declaration phases, wrong/missing
Child, differing trait instances, and a native/JIT call in the positive
fixture. Hand the verified preparation contract back to com-vbzz.
