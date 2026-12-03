---
id: com-ozen
status: open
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
