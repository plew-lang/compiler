---
id: com-wr60
status: open
deps: []
links: []
created: 2026-12-01T02:30:58Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Admit ordinary callable projection roots before collecting layouts

[Associated-member selection](../design/types-and-evidence.md#associated-member-selection)
owns the selected declaring instance. Declaration admission must make the
necessary callable signature roots available before the layout collector
reads them. An authored projection with an unavailable receipt cannot be
replaced by a new lookup on its written selector.

## Reproduction

```plew
trait Parent { type Output }
trait Child: Parent {}
struct Leaf {}
impl Leaf as Parent { type Output = I64 }
impl Leaf as Child {}

fn identity(value: Leaf#Child.Output) -> I64 {
    return value
}

fn main() {}
```

The retained-slot carrier `65f1fa395798` and the com-2yen candidate
`ef5fec439d0f` both stop during declaration type collection with
`associated-type projection names an associated type that is not bound by the
selected conformance`. The candidate reads admitted slots for witnesses, but
ordinary declarations can still reach collection before the general signature
admission pass. The shared collector finds no saved signature and scans the
written Child term.

## Completion

- Admit the necessary authored roots at the owning declaration boundary and
  pass them to layout collection. Keep Raw and generated rows with no authored
  roots distinct. Keep layout collection within the authority boundaries of
  [com-8by9](com-8by9.md) and [com-nfj8](com-nfj8.md).
- Cover an unused declaration, a call in AOT and JIT, Parent and Child
  selectors, projected parameter and result, and generic receiver substitution.
  Check missing and foreign receipts and wrong instances. Establish that a
  projected slot and a plain slot use their own declaration's environment.
- Record the first valid publication, both collection consumers, and the
  retired source fallback. Compare the affected performance and obtain an
  independent review before closing.
