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
- Margin: a program may drop the detail only if its idle silent interval times
  the largest suite-to-idle factor observed for these links stays under half
  the watch (30 s). Record which programs qualify, the saving, and the decision
  (a per-program choice needs a switch in the gate; it is made only if the
  saving outweighs that switch).
- Excluded: deadlines (the watch stays 60 s), other build stages.

## Scenarios

Investigation: the six links measured idle with and without the detail, the
suite-to-idle factor taken from two suites, each program judged by the margin.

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

Method checks: the detail runs report the same progress counts as the gate's
links in `20261217T121223-test-9cc8e4` (for example 1,545,033 for
`frontend/Tests.pw`), so the IR and pipeline are the gate's; the scripts are
`scratchpad/siw1/prep.py` and `link.py` of this work (Runner on `bin/plewc` at
`6957f0580`, whose link path `3b27f7492` does not change), run while no
validation was running.

Without detail the whole machine-code generation is one silent interval, and it
grows with the program. The suite-to-idle factor of the detail links is 2.28 to
2.82 in `20261217T121223-test-9cc8e4` and 2.15 to 2.60 in
`20261217T124418-test-ed345d` (60 to 160 s under load). With the largest, 2.82:

| Program | Estimated silent interval in the suite | Within the margin |
|---|---|---|
| `run/Tests.pw` | 147 s | no |
| `frontend/Tests.pw` | 115 s | no |
| `frontend/FrontendTests.pw` | 60 s | no |
| `codegen/Tests.pw` | 34 s | no |
| `frontend/CheckedProgramTests.pw` | 31 s | no |
| `codegen/BackendTests.pw` | 26 s | yes |

Decision: every combined program keeps the detail. Only `BackendTests` is
within the margin, and dropping its detail would save about 11 s of CPU per
suite, less than the cost of a per-program switch in the gate that would have
to be re-judged whenever a program grows (com-z8aw adds members to these
programs). The factor is measured on detail links, whose output handling adds
load of its own; applying it to links without detail is an assumption.

The detail costs 10 to 16 s per link idle, more in the suite (the supervisor
handles each line). The repository has a real machine-code progress provider,
`FunctionCheckpoint` in `native/llvm_progress.h` used by `emitObjectBuffer`
(`native/llvm_backend.cpp`), but that path always runs the `-O2` pipeline, so
it cannot replace the `-O0` clang link; no clang option gives cheaper progress
for this link. Removing the cost would need such a provider for `-O0` code
generation, a change of its own not taken here.

Independent review: the method reproduces the gate's link (flags,
`-fdebug-pass-manager`, inputs, progress classification and the silent-interval
computation match `process_watch`); required: state the margin and remove the
contradiction of counting `FrontendTests` among the programs that could drop
the detail (both applied above). Suggestion applied in the gate comment: the
combined links take 10 to 54 s idle and about 2.5 times that in the suite.
