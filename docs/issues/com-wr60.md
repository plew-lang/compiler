---
id: com-wr60
status: in_progress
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
- Directly exercise the downstream Raw resolver with an unrelated receiver and
  a wrong trait instance. Require the existing missing-associated-binding
  diagnostic and its Unclassified domain in both cases.
- Record the first valid publication, both collection consumers, and the
  retired source fallback. Compare the affected performance and obtain an
  independent review before closing.

## Checkpoint and completion blocker

On carrier `ef5fec439d0f`, `callable_layout_inherited_projection.pw`
reproduces the refusal in declaration layout collection. The development
candidate `223654095e39` runs existing authored-signature admission before
layout collection and uses the same receiver for parameter and result reads.
The new ordinary/generic positive and all four com-2yen/com-vbzz witness
controls pass check, native AOT and JIT. The 69-row inherited projection
matrix remains 63 passes with the six known met-2yhf failures.

The existing projection boundary matrix changes from 15/15 to 9/15 with
unchanged inputs. The two authored `extern(c)` fixtures
`extern_signature_unrelated_conformance` and
`extern_signature_wrong_trait_instance` are still rejected in all three
modes. Earlier admission reports a Source refusal for the missing exact
conformance instead of the Unclassified legacy missing-associated-binding
diagnostic. The same Source refusal also applies to an ordinary function with
the same projected parameter. With the approved expectations, the authored CLI
matrix including that ordinary function passes 18/18 with unchanged inputs.
[met-o5z0](met-o5z0.md) and [met-2yhf](met-2yhf.md)
retain the downstream non-Source refusal for Raw input; verify that refusal
directly through its owning boundary as part of this task.

Independent source review also found that presence of a saved signature
alone does not validate the requested parameter/result slot. The collector
still needs a strict authored-slot read, with failure for missing or foreign
occurrences and Raw/synthetic behavior only for rows without authored roots.
For generic method layout, the review found that the current reader receives
the instantiated receiver without the implementation binder substitution.
Add a projected layout-bearing output and a plain slot that uses the impl
binder, and verify the actual collector workset as well as program output.
For example, a method declared only by `impl Holder[Bool]` returning
`Leaf#Child.Output` is incorrectly read while collecting `Holder[I64]`.
The admission-order-only candidate accepts the program; `223654095e39`
instead reports `method signature has a foreign selected receiver`.
Apply the collector's method receiver pattern before opening the signature,
and reuse its substitution for both parameter and result slots.
Formal self-host performance of the development candidate is pending.
