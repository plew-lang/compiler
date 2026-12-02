---
id: com-k6io
status: closed
deps: [com-npmq, com-hqnc]
links: []
created: 2026-12-02T08:29:34Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Retain projected operand evidence for abstract provided calls


## Contract and scope

For an abstract receiver with a selected provided method, check arguments
under the exact admitted callable recipes and their original where-clause
identities. Compatible premises for a single trait instance must give the
same result when reordered or combined. Preserve the selected receiver proof
and the method's separate type arguments, clause proofs and equations from
ranking to the final executable. See
[where clauses](../../../spec/spec/02-type-system/06-generics.md#where-句),
[declaration-bound evidence transport](../design/generics.md#declaration-bound-evidence-transport),
and [selected operations](../design/body-checking.md#5-selected-operations-and-evaluation).

This is the abstract Provided operand path, separate from Direct operands
in [com-3ll9](com-3ll9.md) and the nominal Provided signature/result handoff
in [com-7690](com-7690.md). Exclude view formation, lexical Self admission
and new inference rules.

## Confirmed reproduction

Run `plewc --check case.pw` on formal source `cff6eaef` (run
`20261202T080215-self-host-f18c7c`, compiler SHA-256
`239d78b58cbb4201c30d56868973d7a53f0b21f0d6767c60be9fc4749e2d0563`).

```plew
use @Std/Io only { print }

trait Output {
    type Item
    type Tag
}
struct Input {}
impl Input as Output {
    type Item = I64
    type Tag = Bool
}

trait Projector {}
impl Projector {
    fn project[V](source: V, item: V#Output.Item) -> I64 where V: Output[Tag=Bool] {
        return 55I64
    }
}
struct Reader {}
impl Reader as Projector {}

fn forward[R,V](reader: R, source: V) where R: Projector, V: Output[Tag=Bool], V: Output[Item=I64] {
    val result = reader.project(source: source, item: 55I64)
    print(result)
}

fn main() {
    forward(reader: <Reader />, source: <Input />)
}
```

The call rejects with `type mismatch: no trait member matches these
arguments`. Swapping the two Output premises, or using
`V: Output[Tag=Bool, Item=I64]`, succeeds. Replacing `55I64` with `55`
rejects during argument matching in all three forms. The immediately
preceding formal Direct-method result carrier (`d9c01b62`, run
`20261202T064627-self-host-2cd4fc`) gives the same six results.

Independent source review identified the ownership gap.
[`providedMemberMatchRank`](../../src/Codegen/Check/Bounds.pw) prepares
the parameter terms through the legacy reader and returns an integer
rank. Its selector retains the receiver proof, but discards the method
argument match. [The Provided recorder](../../src/Codegen/Resolve/Expr.pw)
reconstructs method arguments and starts a separate signature evidence
collection after selection. That cannot repair a candidate rejected
before admission.

## Completion

- Start with the suffixed forward RED and its reversed/combined GREEN
  controls. Confirm the unsuffixed results and a wrong Bool operand.
- Use the admitted operand recipes and the shared matcher. Preserve the
  receiver proof, method-owned substitutions and independently selected
  where-clause evidence through parameter context, constraints and
  instantiation. Remove the competing argument inference for selected
  evidence. Preserve diagnostic candidates, unrelated overloads and the
  cheap path for calls without projected operands.
- Exercise all premise forms and exact output in check, AOT and JIT.
  Include direct/requirement and existing Provided placement controls,
  invalid operands, receiver-proof identity, and candidate isolation.
  Confirm the retained evidence at the final consumer and run the
  applicable performance gate and independent completion review.

## Development checkpoint

The exact `6ee55e10` fixed point confirms the original order/unsuffixed
RED in check, AOT emission and JIT. The first development candidate uses
the shared admitted operand recipe, carries the method argument match
and where receipts through Provided selection, and seeds the existing
selected signature reader. All six source variants pass check and JIT
with output `55`. The new positive fixture, including independently
bound Self.Seed, two member candidates, an unresolved result binder
and runtime operands, passes check, JIT and native AOT, printing the
checked expected values. Wrong contextual Bool and a mismatched
where predicate still reject on focused cases.

Independent review identified a separate receiver boundary shared with
ordinary trait requirements. A minimal no-method-generic control confirms
both Requirement and Provided reject when the receiver's Tag-only premise
precedes the Item premise. The original exact compiler also rejects.
The repair belongs to [com-npmq](com-npmq.md), now a required prerequisite.
Review additionally requested a nested late-context operand contrast
and a competing projected candidate that acquires a proof before
failing a later argument; these remain within this issue's test scope.

The broader fixture run used a generated list that accidentally treated
the positive filename as a rejection fixture; the printed 87 successful
rows do not certify this gate. Repeat with the right fixture list. The
native component runner also uncovered pre-existing internal test
constructors lacking the new optional SourceSelection evidence field.
The WIP supplies the intended no-selected-evidence input explicitly in
InheritedReaderModesMain and StructuralSignatureMemoMain. Re-run those
probes without changing their assertions. Formal/performance and
final independent completion review are pending.

The receiver proof prerequisite [com-npmq](com-npmq.md) is verified
on the optimized `0a45c9eb` candidate. That candidate passes this
issue's checked-in positive and negative fixtures across the required
entry points. The late-context contrast still refuses an inline empty
array after the parent supplies a known result. The same failure occurs
in an ordinary free function and a nominal method on both optimized
compilers, and an explicitly annotated local binding works. Shared
repair [com-hqnc](com-hqnc.md) is a prerequisite for the final Provided
contrast. Do not close this issue on the current fixture-only success.

## Resolution

Resolved on compiler source `a202e0f5d`. The final optimized candidate
reached the third-generation fixed point with immutable inputs. Formal
median was 8.275813 seconds. Six same-input comparisons against
`0a45c9eb` had a paired median of −10.1 ms and identical emitted LLVM.
The final 119 focused mode outcomes, one expected lazy unchecked-body
control, and 24 internal native profiles passed.
See the [shared verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/deferred-call-context-evidence.json).

All three premise forms, with sufficient type suffix and without it, passed
check, native AOT and JIT and printed 55 in every execution. The committed
overload fixture sends the same projected item to both candidates before
a later seed distinguishes them. Independent review traced transactional
candidate evidence and the chosen receiver and method facts to Mono.
