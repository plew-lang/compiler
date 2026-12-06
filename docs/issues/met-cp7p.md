---
id: met-cp7p
status: open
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
