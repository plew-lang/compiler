---
id: com-ozen
status: in_progress
deps: []
links: []
created: 2026-12-02T15:59:22Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Diagnose and correct the implicit call constraint handoff runtime regression

The unchanged run fixture implicit_call_constraint_handoff passed in 20261130T122107-test-25af70. In 20261202T143530-test-6608a5 its compilation and linkage succeeded and the executable exited 139 without a runtime diagnostic. Both the Nov 30 and final Dec 2 carriers reproduce exit 139 compiling the same frozen e93cbb63b source tree. Locate the first invalid state, determine its owning stage, and repair it. Preserve retained implicit Add and Iterator evidence and bodyless downstream checks. Completion requires a failing runtime reproduction, passing assertions on the fixed candidate, coverage of the responsible boundary and independent review. No specific root cause is assumed.


The current compiler output crashes in the macOS stack guard. With explicit
frame pointers added to a scratch copy of the same emitted IR, the crashing
path includes Frontend lexical-body preparation, `recordExprWithOrigin`,
layout collection, and the repeated `scanLayoutType` / `groundTypeRef` chain,
reaching `receiverPatternArgument`. The unchanged O0 executable still
crashes with soft stack limits of 16, 32, and approximately 64 MiB.
This localizes the failure during frontend analysis. It does not yet
distinguish excessive temporary stack storage from the work driving the path.

The frame-pointer and entry probes established repeated direct recursion of
`scanLayoutType` at its type-argument traversal call site, with approximately
19 KiB per frame in the diagnostic O0 executable. In an exact private
Frontend snapshot, a source-level trace showed the same expression expanding
`Token` at every step (original 798 → grounded 801 → child 800, then 800 →
803 → 802). The collector reapplied the active binder substitution to a
replacement term from the caller at each visit.

Ground each layout root once, then traverse its interpreted parameter/field
children without reopening its binder scope. Authored field roots that need
their own layout environment continue to enter through the grounding boundary.
The latest fixture also reached a now-private helper when built as a separate
module; the unchanged assertion bodies are run in the standard private
Frontend profile with the same output marker and B/C sanitizer registrations.

Matched native diagnostic: the current product with the original assertions
in the private module reproduces exit 139. With only the layout change, the
same carrier builds a program that exits 0, prints exactly
`implicit-constraint-handoff`, and has empty runtime stderr. This compares
the original required assertions, including selected Add/Iterator evidence and
the call without an executable body.
