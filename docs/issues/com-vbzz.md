---
id: com-vbzz
status: closed
deps: [com-2yen]
links: []
created: 2026-11-30T10:56:50Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Match requirement witnesses written through the same inherited projection


## Contract and scope

Admit a trait requirement implementation when an authored projection resolves
to the same declaring trait, instance, and associated member on both sides.
A consistent alpha map must retain both the implementation's binder identities
and the prerequisite path for an inherited projection. Follow
[associated-member selection](../design/types-and-evidence.md#associated-member-selection)
and [signature and adapter obligations](../design/generics.md#6-signatures-adapters-and-returns).
This issue owns declaration-time witness selection. Call-site result inference
and transporting already selected proof/equations are owned by
[met-y2ec](met-y2ec.md).

## Reproduction

```plew
trait Source { type Item }
trait Parent[A] { type Output }
trait Child[A]: Parent[A] {}
trait Process {
    fn project[Value, Argument](value: Value, other: Argument, projected: Value#Child[Argument#Source.Item].Output) -> I64 where Argument: Source, Value: Child[Argument#Source.Item]
}

struct Processor {}
impl Processor as Process {
    fn project[Value, Argument](value: Value, other: Argument, projected: Value#Child[Argument#Source.Item].Output) -> I64 where Argument: Source, Value: Child[Argument#Source.Item] {
        return 42I64
    }
}

fn main() {}
```

The fixed carrier `599743c221ff` and the later scratch compiler
`d0b04b92b4d9` both refuse the implementation as an unwitnessed requirement.
Changing only the implementation parameter's selector from `Child` to
`Parent` resolves the same declaring member and passes check on both. There is
no call site in either input. Renaming the implementation's generic binder
does not remove the original Child-form failure.

## Completion

Trace the mismatch during declaration witness selection to its producer.
Reuse the shared admitted projection and signature comparison. Check same
written inherited and declaring forms, alpha-renamed binders, a genuinely
different declaring instance, and missing or unrelated evidence. Verify the
selected witness identity with native and JIT execution after the dependent
call path under met-y2ec is ready. Complete focused checks and independent
review before closing.

## Diagnostic checkpoint

A traced compiler with the `ac935348` source observed the refusal at
`conformanceRequirementParametersMatch`. Both compared terms print
`Value@54.Output`, but the interpreted requirement has a declaring
trait identity and the witness's written term still has a zero declaration
offset (the Child selector). The Parent-written control succeeds. The
source-side asymmetry is the checked requirement recipe versus the witness
parameter's raw type passed through the conformance receiver's substitution.
Inspect both the normal witness selection and the callable-form selection
in Lower before replacing that read. The witness must keep its own method
parameter IDs and exact declaration evidence; a name-only equivalence or
another ambient lookup cannot repair the mismatch.

The retained-slot candidate reads an authored implementation slot through
the existing lexical signature reader, including its receiver equations.
Callable forms retain original parameter indices until comparison and
synthesize a canonical output type from the selected source before
registering a generated signature. The check-only Child/Parent and
result-only cases pass; alpha-renamed and defaulted inputs execute.
`requirement_nested_projection_default_witness` combines a defaulted witness
and a projected return; exact native AOT and JIT stdout is 42. Differing
unresolved trait instances and missing exact evidence remain rejected.
No formal performance claim applies to this candidate.

Independent review and execution found that the early path can demand the
supertrait receipt of a different concrete conformance before its producer
has run. This gates declaration-witness completion separately as
[com-2yen](com-2yen.md). The licensed lexical read must not compensate by
performing an ambient conformance search or weakening its evidence checks.

Final carrier `7ae0e94c` (product `5fd83f68`) admits Child-written and
Parent-written witnesses, the defaulted callable form and result-only
projection. Native AOT and JIT produce 42 for the alpha-renamed defaulted
witness, its Parent-written counterpart, and the result-only witness.
Check, AOT and JIT continue to reject different exact trait instances
with an unwitnessed requirement, and a missing Child premise with the
trait-view conformance diagnostic. The original Child acceptance test
reproduces the unwitnessed-requirement refusal on `ac935348`.

Resolved by `8d9b53b1` and its prerequisite preparation, verified on
`5fd83f68`. Independent review traced both matching entry points to the
same slot interpretation and confirmed that generated default adapters
retain the original slot index and forwarding target. The added result-only
runtime fixture checks the projected return without a projected parameter.
Formal generation-3 median is 8.187278 s with unchanged inputs; the local
closure leaves the separate call-pattern handoff under met-y2ec.
