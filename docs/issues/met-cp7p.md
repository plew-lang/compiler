---
id: met-cp7p
status: closed
deps: []
links: []
created: 2026-12-06T08:44:54Z
type: task
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Trace refined inherited associated results through existential dispatch


## Required classification

The unchanged `inherited_associated_refined_paths` regression test was
certified in [com-30u1](com-30u1.md). On formal `55bc7cd87` the
ordinary suite rejects the existential `get()` on line 13 as an
unsupported result conversion. The same source accepts the conformance
alone and prints 42 in ORC using the direct concrete call instead.

Read [the selected associated-member contract](../design/types-and-evidence.md#associated-member-selection).
Find the first divergence between the exact result read for the source
payload and the public existential interface. Identify whether the
retained associated output recipe loses the selected parent equation,
or a downstream result-conversion owner diverges after it receives the
correct terms. Demonstrate with the frozen pair and preserve receiver,
declaring trait instance and direct-call results. No blanket conversion
rule or generic inference change.

Close the investigation only with a diagnosed producer, a finite
verification boundary, and independent review. If the first divergence
belongs to this parent, implement the fix or assign a required repair.
If the proof is transferred correctly and a separate owner is responsible,
link its finite repair and classify the parent closure evidence.

## Diagnosis and repair boundary

The same `any Service` call succeeds with `Fixed + Loose`. Declaration
admission validated both edges but retained the first Parent proof even
when it supplied no equation for the selected member. The existential
result plan received a symbolic declaration term and a distinct symbolic
public term. The divergence starts at the projection proof producer,
before conversion. Preserve the first proof as the path-agreement baseline
and retain the compatible admitted path that supplies the member's equation.

The frozen `8e40eff8c335` rejects the unchanged original and the new
`inherited_associated_member_evidence`: Key and Value get their equations
from different paths, and both names are unqualified. The development
candidate prints the required outputs for both, as well as the reversed,
explicit Parent projection and direct concrete controls. Explicitly
adding a binding to the existential type itself is a separate box
formation path: it fails even in a program that never projects or calls
the member. The present cases use the equations already guaranteed by
the interface's supertraits.

## Resolution

Resolved at `a2eca3a01`. The measured fixed-point candidate passes
both public existential fixtures in Check, linked AOT, ORC and the
ordinary suite. The independent reviewer also verified reversed
inheritance, explicit Parent syntax and the conflict rejection with the
same carrier. The saved per-member proof reaches the public and payload
signature readers. The unchanged lazy control leaves conflicts in an
unrequested body dormant.
[Gate record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/inherited-equation-proof-verification.json).
