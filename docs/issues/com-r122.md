---
id: com-r122
status: closed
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

Merging saves about 43 s of CPU per suite. The gate's wall time is estimated,
not measured, from the internal phase of `20261217T131115-test-71be8c` (434 s):
the six builds ran on four workers until 199 s (`run/Tests` link 23 to 194 s,
2.5 times its idle time), the standalone harnesses until about 288 s, then the
members until 434 s; members start only after the standalone harnesses, because
the runner submits each program's members after waiting for the builds in order
(`tests/compiler/test-internal-harnesses.py` around line 523). The merged
program would be built first and alone hold back every member: its build would
end at about 350 to 410 s (compile 19.9 s and link 122.3 s idle, times 2.2 to
3.0), and its 465 members take most of the current 145 s of members, so the
phase would end at about 500 to 560 s, 60 to 125 s later. An idealized schedule
gives the same order (about 426 s at least merged, about 365 s for the current
work). A suite run with the merged program could not reverse that, so it was
not run. The ASan profile also differs: only `run/Tests.pw` is an ASan program,
and the gate has no per-member ASan switch.

Decision: keep the three programs.

The timeline shows another cost: `run/Tests` was built at 194 s but its members
started at 289 s, behind the standalone harnesses. That scheduling is com-ulxa's
question.

Independent review: the comparison is fair (same link command except the IR,
same compiler and sources, measured after the suite); required: base the
critical path on the gate's actual schedule and state that the gate time is
estimated (both applied above). The scratch generation of the merged program and
the separate compiles were one-off commands, not kept.
