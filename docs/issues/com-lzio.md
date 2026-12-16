---
id: com-lzio
status: in_progress
deps: []
links: []
created: 2026-12-16T16:03:27Z
type: task
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Reduce the wall time of the normal suite


## Problem

`./validate test` takes about 85 minutes on the 8-CPU development machine
(`20261214T003303-test-fb0dfa`, compiler `c0cb9fd76`); before
[com-lcu9](com-lcu9.md) put the internal tests under the gate it took about 54
(`20261213T051423-test-c8dfea`). The suite runs several times per task, so the
added half hour is paid on every remaining task of the phase.

Where the added time goes:

| Added by com-lcu9 | Wall time | Source of the number |
|---|---|---|
| 205 internal harnesses, built and run | about 19 min | measured alone: 18 min 47 s with four workers, about 70 CPU minutes |
| about twenty newly registered checker scripts | about 8 min | difference: 81 min of the first gated run, minus 54, minus 19 |
| controls added after review (gate controls, all fourteen return transfer cases) | about 4 min | difference of the runs at 81 and 85 min |

Only the first row is measured directly. The profile records no time per
phase, so the 54 minutes that were there before are not broken down either.

Where the whole 85 minutes go, from the worker events of that run and single
measurements on 2026-12-17:

- **Tests that import the compiler rebuild it, one by one.** 205 internal
  harnesses and 453 fixtures `use` compiler modules (`/Frontend`, `/Ir`, ...):
  run 366, reject 68, panic 7, part 7, partreject 5. One run fixture of that
  kind (`trait_associated_body_environment`) takes 3.9 s to `--check`, 6.2 s to
  emit LLVM IR (66 MB) and 7.4 s to link that IR with clang at -O0; almost all
  of it is the compiler, the test is a few dozen lines. In the run, plewc
  spent about 64 CPU minutes and clang about 76 on invocations of 5 s or more,
  and the internal gate about 70 more (about 21 CPU s per harness).
- **The other fixtures are cheap.** About 2,950 take 0.13 s to compile and
  0.18 s to link; the Python wrappers around each case add about 0.3 s, about
  15 CPU minutes in all.
- **The last 35 minutes are nearly serial.** The first 50 run near the four
  workers; after that the load is about one: registered scripts run one after
  another, and the compiler build of the global module controls (opt about
  36 s, clang about 100 s) is repeated for each of its four modes.
- **Not faster:** lazy JIT of a compiler-importing fixture (`--run`) took
  226 s, direct object emission (`--emit-object`, optimized) 61 s, against
  about 14 s for IR and an unoptimized link.

Eighty internal harnesses are appended to `Frontend`, five to another owning
module, 120 are standalone programs.

Decided (user, 2026-12-17): the present time is accepted for now, and this
task follows com-lcu9 directly, before com-kq6m. Even the 54 minutes before
the gate are too long for the development flow. The planned `test` syntax
([com-8ec0](com-8ec0.md)) is the real form of these tests; until it exists the
suite gets no special mechanism, only the simple shape below.

## Guarantee and Scope

The normal suite takes measurably less wall time on the development machine
with every assertion it makes today: no case, harness, scenario or control is
dropped or moved out of the profile, each harness keeps its own result line,
and the 60-second progress rule holds.

Decision owner: the test rule of `tests/README.md` and the internal harness
runner. Path: `./validate test` -> `tests/harness/test.sh` -> phase runners.

## Adopted shape (user, 2026-12-17)

Tests that import the compiler become **test functions**, gathered into a few
programs. Each program is built once; its one `main` calls the test function
its argument names, and the runner starts the program once per test, so every
test keeps its own process, stdout, exit status and result line, and a test
that panics (by fault or by expectation) ends only its own run.

- A test that does not compile stays an individual test until its defect is
  repaired, so that it does not stop the build of the others. Today two
  compiler-importing run fixtures fail at compile
  (`call_template_result_arguments`, `closure_instance_environment`). A test
  that fails at run time joins its program.
- Programs: the 120 standalone internal harnesses; the 85 harnesses appended
  to an owning module, appended together to one copy of that module (their
  top-level names are made unique once, since they share the module); the
  compiler-importing run, panic and part fixtures, which are internal tests in
  substance and move out of the fixture phases as test functions.
- The compiler-importing reject and partreject fixtures stay individual: they
  assert that compiling fails.
- No generated harness, test discovery or build cache: the programs, their
  `main` and the list of test names are written in the tree. With the `test`
  syntax the functions become `test` blocks and the `main` goes away.

## Order of work

1. Record the wall time of each phase of the profile, to compare before and
   after on the same source.
2. Run the independent scripts of the serial tail concurrently and build the
   compiler once for the controls that each build the same one (the four
   global module modes).
3. Move the compiler-importing tests to the adopted shape, program by program,
   each with its failing set compared against the individual runs.
4. The per-case Python wrappers of the fixture phases, if the remaining time
   still warrants it.

Not adopted: more workers alone (the build per test stays), running the
internal tests only in CI (they would be seen broken only at integration, the
state com-lcu9 removed), rebuilding only changed tests (every one depends on
the compiler source), lazy JIT or direct object emission (measured slower),
separate compilation of the compiler into a library (the compiler and the
language are whole-program, `spec/spec/04-execution/14-concurrency.md`; a
decision of its own, not taken for an interim test form).

## Measurement

No target figure (user, 2026-12-17): the adopted shape is done first, then the
suite is timed and the next step is chosen from that measurement. Before:
`20261214T003303-test-fb0dfa`, 85.3 minutes, failing set of 196.

## Scenarios

This is a refactor of the test form; what the tests assert does not change.

- Every moved test keeps its result: the failing set of the profile is the
  set before the move, under the same names or the declared new names.
- A test that panics inside a combined program fails alone; the other tests
  of that program keep their results (control).
- A test of a combined program that prints a wrong stdout or exits with a
  wrong status fails under its own name (control).
- A test that does not compile stays individual and keeps its result.
- The registration check covers the new programs and their test lists: a
  test function that no list names, or a listed name with no function, fails.
- The profile keeps the 60-second progress rule.

## Excluded

What the tests assert; the ASan profile and its stall
([com-8g8d](com-8g8d.md)); the self-host measurement.

## Completion

The per-phase times are recorded; each adopted measure has its time before
and after on the same source and its failing set unchanged; a control shows
that a test that panics in a combined program fails alone and the others of
that program keep their results; the test
rule and the runner's documentation describe the adopted form;
`./validate test`; independent review.
