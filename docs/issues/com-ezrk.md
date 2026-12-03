---
id: com-ezrk
status: closed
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


The normal harness now runs the two assertion groups inside an exact private
Frontend module snapshot, with two completion markers in one native golden.
The independent comparison found that both assertion bodies are preserved,
including absent, incomplete, wrong-callee, and already-published signature
states, rigid binders, conflicting and transactional matches, and deferred
projections. The original split fixtures are retired from discovery. ASan B
compiles the same profile with the instrumented compiler; ASan C instruments
the generated code and executes both checks with leak detection.

Fixed carrier `a202e0f5d` (SHA-256 `f45fae4bd26692450858c40a727cee4a0490f396e72f30e4213a8bee57b41a7d`)
passed native execution and LLVM22 ASan/LSan C with both golden markers,
exit 0, and empty runtime stderr. The instrumented-carrier B profile check
remains open: the attempt to link its LLVM22 instrumented carrier ended
with watchdog 124 in AArch64 instruction selection before the profile
ran. This is a verification gap, not a fixture assertion failure. The default provided-endpoint profile remains independent
of this profile; it already failed in the compared ordinary suites.

At `01087470f`, the LLVM22 `-O1` instrumented compiler linked successfully
with the standard progress monitor and compiled the call-inference profile
in mode B. The generation-2 fixed compiler reran the same profile natively
and in mode C with the complete golden, including both original markers.
The independent assertion and discovery comparison above remains valid.
