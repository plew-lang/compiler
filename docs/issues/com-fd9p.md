---
id: com-fd9p
status: closed
deps: []
links: []
created: 2026-12-03T10:27:26Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Unify admission of each retained associated selection occurrence

## Contract and reproduction

One authored associated-selection occurrence has one admission authority.
Readers reuse its retained keyed selection and premises. Different source
sites and lexical environments retain separate identity. The adopted
ordinary suite `20261127T121111-test-c32d9f` passed the fixtures below,
whose unchanged inputs fail in the Nov 30 and Dec 2 suites. Direct AOT
emission with fixed `01087470f` exits 1 on each with
`associated selection admission was written twice`:

- `impl_receiver_projection_extension`
- `impl_receiver_projection_placement`
- `retained_method_signature`
- `supertrait_projection_mixed_operands`

The message comes from the duplicate Query occurrence guard in
[`admitAssociatedSelectionOccurrence`](../../src/Codegen/Check/AuthoredTypes.pw).
Identify both writers and their input identities before selecting the repair.

## Design investigation

Start from the [associated-member selection contract](../design/types-and-evidence.md#associated-member-selection).
Treat the current pass boundaries, call paths, and placement of admission as
hypotheses to verify. Trace when the exact occurrence, lexical environment,
selected instance, and proof become available, and when each consumer needs
the admitted result. Use that trace to identify the first competing decision
or misplaced ownership boundary.

Evaluate which stage should own admission and publication together. Consider
the plausible boundaries across the pipeline, including moving the whole
responsibility if the contract warrants it. Give the existing placement and
any proposed placement the same evidentiary standard. Record why the chosen
owner has the necessary inputs and can publish one result for all consumers,
and remove competing paths. The independent review must derive the ownership
boundary from the contract and production paths before comparing it with the
implementer's conclusion.

## Confirmed competing requests

An instrumented copy of `08c4c5bfc` reproduced all four diagnostics.
The writer is the common authored-recipe walker, reached from different
callers with different proof inputs:

| Fixture | First request | Second request |
|---|---|---|
| Receiver projection in extension and at module scope | `checkConformanceSubject`, recipe 9, occurrence 8, implementation scope 42, conformance owner 2, zero assumptions | `admitAuthoredFunctionViewSignature`, same recipe/occurrence, child scope 43, one assumption, function-based owner |
| Retained method signature | `admitImplementationBoundViews`, recipe 12, occurrence 11, implementation scope 40, two assumptions | `admitAuthoredFunctionViewSignature`, same recipe/occurrence, child scope 41, function-based owner |
| Mixed supertrait operands | `admitClosedTraitConstraintOperands`, recipe 2, occurrence 1, trait owner 154, no lexical assumptions | `admitLexicalTraitConstraintOperands`, same recipe/occurrence and owner, one lexical assumption |

The mixed header first admits the closed `Number#Source.Item` operand,
then needs lexical evidence for the separate `Self#Source.Item` operand.
The closed operand already has the exact source recipe and conformance
proof. The lexical request should complete the other operand and retain
the first receipt. The implementation owns the spelling of the receiver
and where clauses. A method that uses their types imports their proofs
through the exact parent and recipe identities.

The first product draft, built from the fixed `08c4c5bfc` carrier,
passes the mixed header in `check`. The three implementation fixtures
still have their original RED. The ordinary-suite gate remains open.

## Same-implementation dependency paths

Two more cases fail in the unchanged fixed-point carrier for
`08c4c5bfc`. Both reach the exact same `U.Item` authored occurrence twice,
from different roots within a single implementation. Neither needs a method
signature to trigger the second write:

- `impl[T, U] Box[T, U] as Stable[T.Item] where T: Project[U.Item], U: Tag`
  reaches the operand first through `checkConformanceTarget` and again
  through `admitImplementationBoundViews` (recipe 13, occurrence 12,
  impl scope 43, conformance owner 2).
- `impl[T, U] Box[T, U] as Stable where T: Project[U.Item], U: Tag`, with
  `type Item = T.Item` in the body, reaches the operand first through
  `checkAndSaveAssociatedBindingRecipe` and again through
  `admitImplementationBoundViews` (recipe 11, occurrence 10, impl scope 42,
  conformance owner 2).

Here `Project[Kind]` and `Tag` declare `Item`, and `Stable` has one
positional type parameter in the first case and an associated `Item` in
the second. The selected where clause retains its argument recipe, so
lowering `T.Item` can carry the original `U.Item` recipe to either root.
Use variants with nominal and trait receivers, and direct and
witness-dispatched calls, to check the owning boundary through execution.

The independent review derived declaration ownership and the closed-to-lexical
trait handoff from the design and baseline before reading the draft. A draft
passed the original four in check, linked AOT and JIT, but it did not close
same-implementation dependencies. In particular, changing declaration order or
accepting a previously occupied selection slot would leave conflicting writers.
Make these roots demand the existing owner result by exact occurrence and
recipe identity. Preserve the restriction that an early receiver cannot use
its own future trait-subject proof, and bind imported clauses to the exact
callable row or selected conformance witness. Keep partially checked selection
receipts invisible if their owning request fails. Retain the successful closed
operand while completing a lexical header and check the full consumer path.

## Candidate

The implementation indexes authored where operands at declaration preparation.
A receiver, conformance target or binding that borrows an operand recipe
requests its owner's admission before consuming its proof and equations.
The declaration sweep completes unrequested operands and methods import the
sealed parent results by original recipe. An indexed trait subject supplies
its independent bounds until its admission is published. A where operand
stores only its local proof rows and dependency recipe IDs. A reader visits
each admitted dependency once, including when two branches share an operand.
Callable and
witness readers relate imported premises by retained source clause identity.
The call projection reader carries the selected immediate output and its
normalization derivation alongside the interpreted type.

The fixed pre-change carrier reports duplicate admission for the three new
ordinary fixtures (`impl_where_projection_conformance_target`,
`impl_where_projection_associated_binding`, and
`impl_where_projection_callable_witness`). The draft passes them, the four
original repros, and the two existing concrete/nested provided-receiver
controls in check, ORC, and AOT emission. The shared-dependency fixture
also fails on the fixed carrier and reaches the same authored operand from
two branches of one trait argument in the draft. Confirm the final candidate
with linked execution, the internal duplicate/publication controls, the ordinary
suite, and formal self-host.

## Performance and remaining validation

`b9f7b2697` reached a generation-2 fixed point at 8.438521 s, with
43 focused results across check, linked AOT and ORC. The private lexical
header, write-once publication and shared-operand dependency tests passed.
In five alternating runs on the same source, its median paired cost
against the prior carrier was +0.101071 s, with identical LLVM output.
Independent review identified repeated transitive receipt copies, addressed
by the dependency graph, and separately checked the equation lookup cleanup.

`6973b554c` skips unnecessary parent table lookups and reached a
generation-2 fixed point with unchanged inputs, at a formal median of
8.543291 s. Six balanced same-source rounds against both older carriers
then measured a median of 8.331466 s and a paired delta of +0.000142 s
against `08c4c5bfc` and -0.038598 s against `b9f7b2697`. All runs emitted
identical LLVM. The same compiler hash, source manifest and LLVM hash match
the formal run, so the excess above the limit did not require a compiler
or source change. These rounds are diagnostic measurements. The formal median meets the current
[Stage 3 limit](../../../agents/validation.md#自己コンパイル性能基準).
The source diff has an independent review.

The exact measured compiler passed 43 focused check, linked AOT, and ORC
results. [com-fatn](com-fatn.md) reconciled its ordinary suite against the
preceding run. The unchanged `source_derived_assumption_evidence` fixture now
compiles and links but aborts when it sees `receiver proof belongs to another
implementation`. Its ordinary function tests rejection of a forged lexical
premise. The candidate routes implementation/conformance premises through
`retainedImplementationCallableClause` before establishing that the lexical
owner is an implementation method. Follow this existing evidence boundary
through both lexical and whole-target consumers. Preserve the valid method
cases and the foreign-premise refusal. The final ordinary-suite gate remains
open.

## Completion

Trace each occurrence's producer, first admitted proof, duplicate request,
and first and final readers. Repair the responsible admission boundary.
Preserve the guard against contradictory re-publication and against
reusing evidence from a different owner, scope or term. Pass the four
original fixtures, the same-implementation dependency cases above,
and targeted controls for distinct occurrences and invalid second publication.
Finish with independent review and ordinary-suite reconciliation under [met-wxn1](met-wxn1.md). Keep authored terms, the
trait selection rules, and backend behavior outside the repair.

## Callable premise scope

The optimized `97c4f753e` normal suite reproduced the
`source_derived_assumption_evidence` runtime failure at exit 134 with
`receiver proof belongs to another implementation`. All four original
duplicate-publication fixtures pass on the same carrier. The failing
control is still the original unmodified fixture.

Common callable clause lookup distinguishes the absence of an
implementation method from invalid evidence for a known implementation.
The lexical checker refuses an unavailable premise itself. Receiver
preparation and concrete replay require an implementation row and keep their
specific errors for missing or inconsistent identity. The lookup returns
only the verified callable row index, and retains the owner, exact source
clause, bound, and duplicate checks. Confirm both lexical-body and
whole-target refusal, plus the previously repaired genuine method cases.


## Resolution

`55bc7cd87` confirms the unchanged two-entry lexical proof test and the
private owning/foreign/free callable cases. The receiver-preparation
diagnostic for a malformed non-method request now identifies a missing
callable clause at the bound site. The final reader and real-method
foreign proof diagnostics keep their original contract.

The [integrated evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/forwarding-and-callable-premise-verification.json)
covers all four original and six dependent controls, exact normal/gen,
and the generation-2 fixed point at 8.249764 s. The earlier performance
difference did not recur in eight warmed, same-input pairs. The full
normal run resolves the former failure with no new regressions versus
the recent baseline. Independent final review confirmed closure.
