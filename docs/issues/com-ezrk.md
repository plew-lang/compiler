---
id: com-ezrk
status: open
deps: []
links: []
created: 2026-12-02T15:59:22Z
type: task
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, verification]
---
# Move private projected-call assertions to the compiler internal test boundary

The unchanged internal fixtures associated_literal_signature_authority and call_type_argument_constraints passed in 20261130T122107-test-25af70. Against frozen e93cbb63b both prior and final carriers correctly reject the fixtures because constructCallParameterEnvironment and matchCallTypeArguments are now private. Preserve the asserted associated-literal signature authority and call-type argument constraints through an internal harness or supported semantic boundary. Keep the helpers private. Completion requires showing the assertions cover the original guarantees and are executed by ordinary validation, reporting their outcomes and obtaining independent review.

