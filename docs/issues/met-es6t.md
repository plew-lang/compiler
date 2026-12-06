---
id: met-es6t
status: closed
deps: []
links: []
created: 2026-12-06T08:44:53Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Preserve inherited associated equations when admitting trait signatures


## Contract and evidence

[met-wxn1](met-wxn1.md) owns retention of inherited member selection and
its selected equations through source admission. The adopted
[spec/08](../../../spec/spec/02-type-system/08-traits.md#継承を含む関連型の一意性)
and [associated-member design](../design/types-and-evidence.md#associated-member-selection)
require a usable exact declaring instance and the proof carried by the
complete inherited graph. Preserve the existing successful behavior
certified for `inherited_associated_rhs_equations` in [com-30u1](com-30u1.md)
and [com-zzf3](com-zzf3.md).

On formal `55bc7cd87` the unchanged fixture rejects line 6 in both Check
and ORC: selected conformance evidence does not satisfy its declaration
conditions. Deleting all conformances, provided methods, and call sites
still fails the inherited requirement signature. Reversed
supertrait order does not change it. Explicitly naming `Self#Parent.Key`
instead of the inherited lexical `Key` passes that declaration then
fails when the provided signature also needs the same relationship.
This is a false rejection of a successful contract, not the
Missing/Ambiguous transport owned by [met-2yhf](met-2yhf.md).

## Completion

Trace the first admitted condition, the proof/normalization context passed
at the request that refuses it, and the first comparison that diverges.
Repair the responsible proof or recipe boundary without substituting from
a different candidate, rerunning name selection, or making proof checks
inconsistent between authored spellings.

Use a declaration-only RED, reversed edges, explicit projection and
provided controls. Retain multiple paths to the same instance and reject
nonmatching parent instances or genuinely conflicting equations. Confirm
the original fixture and its exact output through Check, linked AOT and
ORC, and verify the admitted original clause and selected proof are
consumed downstream. No new language rule. Obtain independent review
and reconcile the final candidate with the parent's gates.

## Result before formal validation

At `b850a7c7f` the query normalizes the receiver and positional trait
arguments for candidate identity. Admission checks the original predicate
RHS against the verified inherited proof. The old query put `Key = I64`
in the graph although its proof still supplied `Key = Self#Other.Value`.
The signature recipe still interprets the latter using the admitted
lexical equations.

The frozen `8e40eff8c335` rejects the declaration-only fixture added
here at the expected Check site. The development candidate passes the
new fixture and original `rhs_equations` in Check, linked AOT and ORC.
The independent reviewer ran reversed inheritance, an explicit Parent
projection, convergent paths and conflict/distinct-instance controls.
No required implementation changes were found.

## Resolution

Resolved at `b850a7c7f`, verified in uninstrumented `a2eca3a01`.
The exact fixed-point candidate passed both fixtures in Check, linked
AOT and ORC and the ordinary suite. The original prints 42 and 43; the
declaration-only fixture has empty output. Independent final review
confirmed the raw clause, all-edge admission and downstream recipe
responsibilities and the reconciled gates.
[Gate record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/inherited-equation-proof-verification.json).
