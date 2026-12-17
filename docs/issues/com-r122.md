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

## Result

Measured idle after com-siw1, with the gate's link command for these programs
(`-O0`, `-mllvm -debug-pass=Executions`, `-fdebug-pass-manager`): a scratch
program `tests/compiler/MergedTestsScratch.pw` (removed after its compile)
whose `main` dispatches the 465 members of the three programs, against the
three programs as they are (their links from com-siw1's measurement).

| | Merged | `run/Tests` + `frontend/Tests` + `codegen/Tests` |
|---|---|---|
| Compile | 19.9 s | 10.1 + 13.3 + 8.1 = 31.5 s |
| Link | 122.3 s | 68.3 + 58.6 + 26.6 = 153.5 s |
| Longest single step | 122.3 s link | 68.3 s link |

Merging saves about 43 s of CPU per suite but makes the longest link of the
gate 54 s longer idle, about two minutes in the suite (links run 2.2 to 2.8
times their idle time there, com-siw1), and the gate's phase ends with its
slowest program. Decision: keep the three programs.
