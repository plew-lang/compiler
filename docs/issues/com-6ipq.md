---
id: com-6ipq
status: closed
deps: []
links: []
created: 2026-12-06T03:50:49Z
type: task
priority: 1
assignee: Koji Murata
parent: met-k93s
tags: [frontend, generics, diagnostics, verification]
---
# Reject fixed where predicates at declaration admission

## Contract and scope

Implement the [fixed where predicate decision](../../../spec/decisions/reject-fixed-where-predicates.md) at [declaration admission](../design/generics.md#declaration-bound-evidence-transport). Classify every authored trait predicate, including each predicate joined by `+`, against its own lexical type environment. Use the resolved subject, positional trait arguments, and associated-type binding values. Interpret nominal Self through that environment and retain authored operands for source diagnostics. Refuse a fixed predicate before publishing any premise for it, without asking the conformance solver whether it holds. Apply the same rule across authored declaration forms and in the Syntax and value-AST paths. Later substitution of an already admitted predicate can produce a concrete obligation.

Source conformance selection, callable projection and layout replay remain owned by [met-k93s](met-k93s.md). Do not change generic inference or the semantics of dependent conformance conditions.

## Acceptance

- Start with a projection-free case accepted under the old rule. Require a Source error on the fixed predicate at declaration admission. Cover satisfied and unsatisfied conditions, unused declarations, explicit nominal names, fixed nominal Self, and a fixed predicate mixed with dependent predicates in comma and plus forms.
- Preserve abstract Self and generic nominal Self, fixed subjects with a parameter in positional arguments or associated-type bindings, and premises that become concrete after declaration checking. Check that accepted obligations reach final use and rejected predicates cannot authorize a type view or proof.
- Audit and migrate existing fixed-subject fixtures whose original assertion is still needed, including conditional conformance and its nested controls. Keep the coverage of their original applicability and evidence claims.
- Run focused Check, AOT, and ORC controls and the affected existing tests. Record the producer-to-consumer evidence and obtain independent review before closure. The parent owns integrated self-host and the callable layout gate.

## Resolution

Resolved in product `7b9ea2410`, with tracked fixtures through `97c4f753e`.
Both existing lowerer entry families validate the predicate while preparing
its authored operands. Before a nominal impl receiver is fully formed, a
clause whose dependency is undetermined supplies only a name selector, with
no equality or conformance proof. A separate proved dependency retains its
authored equalities. The finished receiver is substituted before all clauses
are admitted. The existing struct/enum-header where syntax gap was already
recorded in [com-0n6g](com-0n6g.md) and is outside these lowerer entry routes.

[Focused verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/fixed-where-admission-verification.json)
records RED on `2d6f25ebd`, Check/AOT/ORC for 10 accepts and nine Source
refusals, and linked Value AST controls that inspect publication counts.
The optimized normal suite ran the migrated internal boxing fixture
successfully. The independent review reconciled early proof publication,
stale nominal Self and independently dependent receiver equations. It found
no outstanding mandatory correction. [met-k93s](met-k93s.md) retains the
integrated layout, performance and suite reconciliation.

## Final embedded fixture migration

The optimized normal suite exposed another embedded source in
`retained_supertrait_evidence`. Its fixed `Foreign: Parent[I64]`
predicate now causes analysis to refuse before the test can compare
proofs. In `db41818af`, `Foreign` has a type parameter and both implementations
retain `Parent[I64]`. Independent review confirmed that the adjacent
foreign declaration is still the referenced condition. The frozen formal
carrier rejects the original embedded program at the fixed predicate and
passes both Check of the migrated program and the linked internal fixture.
This was the only new failure relative to the previous normal suite.
