---
id: com-siw1
status: closed
deps: []
links: []
created: 2026-12-17T12:40:43Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Measure whether internal gate links need machine-pass detail

## Problem

The internal harness gate links each combined program with
`-mllvm -debug-pass=Executions` so that its silent machine-code generation
reports progress to the 60 s watch (`tests/compiler/test-internal-harnesses.py`).
In `20261217T121223-test-9cc8e4` these links took 60 to 160 s each under load. For the program
preparation program (com-k76d) the same detail doubled an `-O0` link (11 s to
22 s) while the silent interval without it was about 11 s. `tests/README.md`
requires the detail only for an actual gap the watch cannot otherwise see.

## Guarantee and Scope

- Measure each combined program's link with and without the detail on an idle
  machine: time, and the longest interval without a progress event.
- Keep the detail for a program whose silent interval is not well within the
  watch (state the margin used); drop it for the others and record why.
- Excluded: deadlines (the watch stays 60 s), other build stages.

## Scenarios

- A program whose silent interval is within the margin links without detail
  and still passes in the suite.
- A program over the margin keeps its detail.

## Completion

Measurements and the decision recorded; the suite keeps the failing set of `20261217T121223-test-9cc8e4`;
independent review.

## Result

Measured on an idle machine: each combined program's IR built by the gate's
own `Runner.build_from` (its link recorded, not run), then the gate's link
command run with and without `-mllvm -debug-pass=Executions`, both with
`-fdebug-pass-manager` as `native_build` adds it; the silent interval is the
longest time between two lines the supervisor counts as progress.

| Program | Link with detail | Without | Silent interval without |
|---|---|---|---|
| `run/Tests.pw` | 68.3 s | 53.9 s | 52.2 s |
| `frontend/Tests.pw` | 58.6 s | 42.6 s | 40.7 s |
| `frontend/FrontendTests.pw` | 33.9 s | 22.6 s | 21.3 s |
| `codegen/Tests.pw` | 26.6 s | 13.8 s | 12.2 s |
| `frontend/CheckedProgramTests.pw` | 24.9 s | 12.3 s | 10.9 s |
| `codegen/BackendTests.pw` | 21.9 s | 10.5 s | 9.2 s |

Without detail the whole machine-code generation is one silent interval, and it
grows with the program. In the suite these links take about 2.5 times as long
(60 to 160 s in `20261217T121223-test-9cc8e4`), so the two largest programs
would exceed the 60 s watch and `FrontendTests` would come near it.

Decision: every combined program keeps the detail. Dropping it for the four
small programs would save about 12 s of CPU each (about 50 s per suite), but
only while they stay small: com-z8aw moves more probes into these programs, and
a per-program choice by current size would have to be revisited as each grows.
The detail costs 10 to 16 s per link; a cheaper real progress provider for
machine-code generation would remove that, and none is available from clang's
options today.
