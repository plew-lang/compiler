---
id: com-fd9p
status: open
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

## Completion

Trace each occurrence's producer, first admitted proof, duplicate request,
and first and final readers. Repair the responsible admission boundary.
Preserve the guard against contradictory re-publication and against
reusing evidence from a different owner, scope or term. Pass the four
fixtures and targeted controls for distinct occurrences and invalid
second publication. Finish with independent review and ordinary-suite
reconciliation under [met-wxn1](met-wxn1.md). Keep authored terms, the
trait selection rules, and backend behavior outside the repair.
