---
id: com-wr60
status: closed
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
  Cover an associated function owned by a trait namespace, including its
  lexical Self binding during declaration collection without an ABI receiver.
  Check missing and foreign receipts and wrong instances. Establish that a
  projected slot and a plain slot use their own declaration's environment.
- Directly exercise the downstream Raw resolver with an unrelated receiver and
  a wrong trait instance. Require the existing missing-associated-binding
  diagnostic and its Unclassified domain in both cases.
- Record the first valid publication, both collection consumers, and the
  retired source fallback. Compare the affected performance and obtain an
  independent review before closing.

## Implementation and verification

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

The collector now matches the method receiver pattern before reading any
slots. Parameters and results share the selected impl-binder substitution.
Authored projection slots validate exact occurrences and read admitted roots;
the physical walk consumes the resulting term and defers open projections
while collecting independent concrete children. Raw rows retain the legacy
resolver; a provided placement reads its source declaration's slot.

`callable_layout_specialized_receiver` failed on `223654095e39` and now
executes in AOT/JIT. The inherited callable control includes an unused provided
placement, which failed when the reader used the placement's function ID.
`CallableLayoutSignatures` observes both the plain parameter and projected
result in the actual workset of an unused generic method.
`CallableLayoutReceiptMain` rejects missing or substituted receipts at the
collector and succeeds after restoration. `RawProjectionBinding` passed the
two Unclassified negatives and its exact positive directly in the raw resolver.
The dependent receiver fixture `inherent_receiver_projection_argument_binder`
rejects after layout collection with the same error before and after this
change; the matching and selected-execution path is tracked by [com-3jtd](com-3jtd.md).

Independent review confirmed the repaired source/Raw distinction, provided
owner, and handling of open children. [Timing evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/callable-layout-checkpoint.json)
shows a diagnostic same-source increase from 91.74 s to 94.66 s with
`clang -O0`; emitted LLVM differs only in embedded TypeTerm symbol IDs.
After applying the cheap receiver-name filter before the trait check, the
24-method/28-receiver stress still spends about 0.116 s in layout collection
versus 0.057 s before matching and reading the slots.

Revision `12cb01aa` reached generation-3 fixed point at 8.330692 s. On the
same source, the optimized `ac935348` and `12cb01aa` compilers measured
8.007 and 8.064 s; layout collection increased from 0.225 to 0.329 s.
The O0 variant with the same receiver patterns but plain return types accounts
for 0.054 of the projected variant's 0.061 s collector increase. This places
most of the extra work in the path shared by plain and projected slots.

Independent review identified a trait namespace associated function whose
projected signature was rejected during declaration layout collection. The
fixed `12cb01aa` compiler reproduces the missing lexical Self binding. The
collector now supplies the existing lexical binding and uses declaration
recipe interpretation for an open receiver. Closed plain slots skip explicit
substitution and keep the existing layout walk. The new fixture passes in
check, AOT and JIT; 18 projection controls pass with unchanged inputs.
Independent source re-review confirmed both changes. The closed-slot stress
shift is below 1 ms in the collector, so it does not explain or recover the
larger regression.

Layout discovery now reads the append-only callable catalog by receiver name
in registration order. The bucket only filters candidates; nominal identity,
receiver pattern matching, substitutions, and retained roots remain checked
as before. The diagnostic O0 check of the same compiler source takes
65.98 → 65.33 s overall and 5.42 → 4.69 s in layout collection. The AOT
comparison emits byte-identical LLVM. With 1,200 unrelated functions the
synthetic collector takes 0.132 → 0.117 s; the low-collection control is
flat overall.

Resolved in `5fd83f68`. The declaration frontend completes
`admitAuthoredFunctionViews` before either the direct declaration scan or
recursive generic member scan. Both consume the same authored slots. A
registered Source projection with missing or substituted admission data fails
at the reader; a projection without source ownership keeps the Raw path.

Final optimized carrier validation passed with unchanged inputs and a
generation-3 fixed point at 8.187278 s. Against `12cb01aa` on the same
`5fd83f68` source, total time was 8.054 → 8.052 s and layout collection
0.331 → 0.211 s. On that carrier, five AOT/JIT fixtures, all 18 projection
controls, and all three native workset/Raw/receipt probes passed.
Independent closure review confirmed that the evidence satisfies the
layout admission boundary. The separate dependent receiver execution
and whole-matrix refusals remain owned by com-3jtd and met-2yhf.
