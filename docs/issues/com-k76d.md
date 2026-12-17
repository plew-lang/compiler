---
id: com-k76d
status: in_progress
deps: []
links: []
created: 2026-12-17T02:39:40Z
type: task
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Build the program preparation probes as one test program


## Problem

The unit `program_preparation` of `tests/harness/normal-checks.sh` is the
longest unit of the normal suite (534 s in `20261217T015453-test-a99d6e`).
`tests/compiler/frontend/test-program-preparation.py` builds four probes,
`PreparedProgram.pw`, `FrontendInputs.pw`, `DiagnosticValues.pw` and
`StringLiteralValues.pw`, each with `plewc --emit-object` (the in-process
`-O2` pipeline and single-threaded code generation) and links each without
LLVM. On an idle machine the unit took 303 s: `PreparedProgram` 120 s and
`FrontendInputs` 153 s to build (about 7 s of each is the frontend; the rest
is LLVM: about 30 s shared IR work, 20 s `-O2`, 63 to 92 s code generation),
124 cases 26 s, the two small probes 3 s.

## Guarantee and Scope

- The four probes become test functions of one program,
  `frontend/PreparationTests.pw`, whose `main` calls the test its first
  argument names, built once and linked without LLVM (`otool -L`).
  `PreparedProgram` reads the CLI arguments after that name
  (`runFrontend(firstArgument:)`), so its terminal and returning diagnostics
  are still compared with the selected compiler on the same arguments.
- The optimization level of that one build is chosen by measurement: `-O2`
  (one `--emit-object` build, faster cases) against `-O0` (IR and clang,
  faster build, slower cases) (user, 2026-12-17).
- What the script asserts does not change: the 124 cases, the explicit
  inputs, the returning diagnostic rendering and the string literal decoding,
  each with its expected output files.
- `DiagnosticValues` stops being an internal harness of its own: the same
  stdout and stderr files are checked by this script, which already ran it.
- Excluded: what the cases assert; other units.

## Scenarios

Behavior-preserving refactor of the test form.

- Every case keeps its result on `HEAD` (the known failure
  `trait_subject_cycle_extension_crossmodule/Main` stays the only one).
- The four sections print the same PASS lines and the final count line.
- The probe binary has no LLVM dependency.
- Registration accepts the new program file and the consumed members.

## Result

The four probes are test functions of `frontend/PreparationTests.pw`, built
once at `-O0` (user, 2026-12-17): its IR from the selected compiler, linked by
the selected LLVM clang through `native_build.logged` with per-stage logs under
`--out`. Measured on an idle machine with the same script and both builds (124
cases, the one known failure, 126 PASS lines, no LLVM dependency in either
binary):

| Build | Total | Build | Cases and sections |
|---|---|---|---|
| Before: four `--emit-object` builds | 303 s | about 276 s | 26 s |
| One `--emit-object` (`-O2`) build | 176 s | 150 s | 26 s |
| One `-O0` build (chosen) | 110 s | 29 s | 81 s |

Of the `-O2` build, 141 s is LLVM (shared IR work 33 s, `-O2` 22 s,
single-threaded code generation 87 s), more than the 55 s the `-O0` cases add.
The `-O0` link takes 11 s without machine-pass detail and 22 s with
`-debug-pass=Executions` (twice each); its machine code reports no progress
for about 11 s, within the 60 s watch, so the link keeps no detail
(`tests/README.md`). The final script runs in 101 s idle with the same result.

- `./validate test` `20261217T040544-test-c05c1b` (on `e3aa54564`): 19.6 min
  (before `20261217T015453-test-a99d6e`, 20.1 min), the same 196 failures
  (the `failing:` lists are equal); the known case fails with the same
  `AssertionError((name, b''))`. `program_preparation` 534 s → 202 s; it is no
  longer the longest unit (self-host measurement 311 s). The phases alone
  (setup 123, run 560, internal 345, panic 13, reject 94, part 31,
  partreject 6) now bound the suite.
- After that run, the link dropped the machine-pass detail and
  `normal-checks.sh` passes `LLVM_CONFIG="$LC"` to the unit as to the other
  LLVM units (`./validate` already sets it, so the run above used the same
  toolchain). Evidence: the script alone (101 s, the same 124 cases, one known
  failure, 126 PASS lines, `otool -L` libSystem only) and
  `tooling/test-internal-harness-gate.py` (rc 0).

Independent review (`be5069f3e..e3aa54564`): no blocker; the cases, `raw`
locations, expected exits and outputs, section lines and final line are
unchanged, the argument shift is right in the terminal, returning and `--gen`
modes, the other three tests read no argument, the normal-checks gate and its
control test match, every build stage is watched, ASan coverage is unchanged
(the removed harness declared no `asan`), and registration names every member.
Its two open points are closed by the run above (the same failure reason; the
reported 130 lines included the `time` line, the script prints 129). Applied:
`LLVM_CONFIG="$LC"` and the measured detail decision. Not applied: deleting
`check.ll` after the link (one file; the runtime directory is removed at the
end of the run).

## Completion

The chosen level and both measurements are recorded; `./validate test` keeps
the failing set of `20261217T015453-test-a99d6e`; independent review.
