---
id: com-2yen
status: closed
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

## Implementation checkpoint

Both REDs reproduce on the retained-slot carrier `65f1fa395798`. Admission
now prepares the exact conformance at each retained graph edge before asking the
strict reader to replay it. The producer publishes the completed table once,
detects re-entry and restores its preparation state on error. The private
nominal dependency phase retains its actual Raw/Source authority only for the
duration of the phase. Trait identity is checked with the saved index and owner
offset.

The ordinary witness reached declaration layout collection after admission;
the generic-receiver control also reached generic member layout collection
and abstract body checking. Both layout paths use one callable root collector,
and the abstract checker reads the lexical parameter slot. The candidate
`ef5fec439d0f` passes check, AOT and JIT for ordinary, defaulted and generic
receiver witnesses, and preserves the existing nested default witness. The
wrong Child instance is rejected with a Source diagnostic in all three modes.
The 69-row inherited projection matrix has the same 63 passes and six
`met-2yhf` diagnostic failures as the input carrier, with unchanged inputs.
This is a development candidate. Formal self-host timing of this revision is
pending.

Independent review reproduced the separate ordinary non-witness admission
ordering defect, now owned by [com-wr60](com-wr60.md). Required follow-up here
includes the exact phase-authority, generated/inter-trait, and cycle controls,
and a generic receiver with a projected return. The finite checkpoint does not
close this issue.

On formal carrier `7ae0e94c` from `5fd83f68`, an inter-trait Parent
conformance, a generic receiver with an inherited projected result, and a
Child that uses a generated Eq conformance each execute with the expected
result through AOT and JIT. The generated case uses an actual macro output
from a separate annotated source. Both the previous `ac935348` and current
compiler refuse the combined source during `--gen`, before its generated
part exists. [met-8b8w](met-8b8w.md) owns that generation-before-admission
gap. The standard gen gate `20261201T071907-gen-9e7ff8` passed with fixed
inputs. The circular Source premise fixture still rejects at its expected
trait-view diagnostic. `SupertraitAdmissionMain` runs real declaration loading
with both origins in the ordinary and early callable-form paths. It confirms
Source versus Unclassified failure, private phase restoration, the re-entry
guard and preservation of the parent's marker, and repeat failure without
publishing a supertrait receipt. Removing the phase-origin assignment in an
isolated build made the probe fail for the expected authority mismatch.
Writing Parent directly also passed check, AOT and JIT with and without a
defaulted parameter. The missing Child and wrong-instance inputs rejected
in all three modes on the current formal carrier.

## Completion

Trace the retained Child-to-Parent prerequisite producer against early
callable-form selection and ordinary authored signature admission. Use
the current conformance proof path and prepare only dependencies established
by the selected authored operation; preserve valid generated/inter-trait
conformances and explicitly check cycles and unready/error outcomes.
Cover the Child and Parent controls in both declaration phases, wrong/missing
Child, differing trait instances, and a native/JIT call in the positive
fixture. Hand the verified preparation contract back to com-vbzz.

Resolved by `91ef53e6`, verified with product `5fd83f68`. Early callable-form
matching and ordinary authored admission prepare the dependency selected by
the retained Child edge; the signature reader only replays published evidence.
The independent review required a discriminating early-path authority probe
and an ordinary Parent control. Both passed, including the failed-origin
mutation. The generation phase refusal remains assigned to met-8b8w.
