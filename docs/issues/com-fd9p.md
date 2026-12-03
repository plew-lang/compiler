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

## Completion

Trace each occurrence's producer, first admitted proof, duplicate request,
and first and final readers. Repair the responsible admission boundary.
Preserve the guard against contradictory re-publication and against
reusing evidence from a different owner, scope or term. Pass the four
fixtures and targeted controls for distinct occurrences and invalid
second publication. Finish with independent review and ordinary-suite
reconciliation under [met-wxn1](met-wxn1.md). Keep authored terms, the
trait selection rules, and backend behavior outside the repair.
