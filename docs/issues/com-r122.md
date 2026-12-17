---
id: com-r122
status: in_progress
deps: [com-siw1]
links: []
created: 2026-12-17T12:40:44Z
type: task
priority: 3
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Decide whether to merge the owner-free internal gate programs

## Problem

Three internal gate programs have no owner (`run/Tests.pw`, `frontend/Tests.pw`,
`codegen/Tests.pw`), so their members could share one build, saving two
compiler-scale compiles and links. One program also makes its link the single
longest step of the gate, which may lengthen the gate's critical path.

## Guarantee and Scope

- After com-siw1, measure the merged program's build and the gate's wall time
  against the three programs; merge only if the suite is faster.
- Excluded: owner programs.

## Completion

The measurement and the decision recorded (merged, or kept with the numbers);
if merged, the suite keeps the failing set of `20261217T121223-test-9cc8e4`; independent review.
