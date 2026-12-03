---
id: com-lyhi
status: open
deps: []
links: []
created: 2026-12-03T09:24:03Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, verification]
---
# Preserve existing obligation API visibility around private conversion receipts

## Contract and RED

The new private `impl Comp` after `recordDeclarationConversion` in
`5b8772db2` also enclosed the remainder of the original public impl in
`src/Codegen/Check/Obligations.pw`. The new Source receipt operations need
private access. That change should preserve the prior callable boundary for
unrelated obligations, conversion, and exact evidence checks.

Ordinary suite `20261203T080255-test-90c39f` found 21 new compile rejects at
private method calls and changed `witness_projection_normalization_evidence`
from a runtime abort to an earlier private-method rejection. The previous
suite was `20261202T143530-test-6608a5`. Both suites had immutable inputs.
See the [comparison and exact fixtures](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/whole-reconciliation-01087470.json).

## Completion

Recover the previous visibility for the inadvertently moved methods, keeping
the receipt issuer, query, and Source owner decisions private. Enumerate the
affected public signatures against the parent of `5b8772db2`. Exercise all
22 affected internal inputs without weakening assertions and rerun the
classifier's eight rejection and Raw/owned controls. If a previously failing
assertion becomes reachable again, reconcile it separately against the
adopted baseline and its existing owner. Use the ordinary suite and an
independent review to confirm the restored boundary.

Do not expand the public compiler API beyond its former exposure or change
Plew visibility rules. Deliberate privatization requires migrating and
verifying its callers under its own contract.
