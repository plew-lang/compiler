---
id: com-lzio
status: closed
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
  kind (`TraitAssociatedBodyEnvironment`) takes 3.9 s to `--check`, 6.2 s to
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

## Result

Implemented on compiler `feature/source-aggregate-facts` (`15f52a57d` ..
`HEAD`):

- **Internal harnesses.** 188 of 205 are members of four programs:
  `frontend/Tests.pw` (113 standalone), `frontend/FrontendTests.pw` (70
  appended to `Frontend`), `frontend/CheckedProgramTests.pw` (3 appended to
  `CheckedProgram`), `codegen/Tests.pw` (2). A member's `main` became
  `test<Stem>()` and its argument indices moved up by one. Programs of their
  own: the checker probes (3), the ASan harness, the harnesses with adapters
  (10), the single owners `DeclarationProgram` and `Mid/Verify`, and
  `DiagnosticValues` (program preparation compiles it as an entry). The link
  of a combined program passes `-debug-pass=Executions`: the code generation
  of `run/Tests.pw` (120 MB of IR) reports nothing for more than 60 seconds
  even on an idle machine (plain clang: 63.2 s unwatched, stalled at 63 s under
  the watch), and with the pass detail it completes in 77.0 s, a cost of 14 s
  the progress rule requires.
- **Compiler-importing fixtures.** 350 run/panic fixtures are members of
  `run/Tests.pw`, which the ASan profile also builds instrumented as one
  program. A panic expectation became the exact `panic: ...` stderr; the two
  passing tests that print diagnostics to stderr got stderr goldens (run
  fixtures ignored stderr). Twenty-three stay fixtures: two do not compile,
  twenty-one are inputs of other checks (the ASan ownership list 14, return
  transfer 3, an origin check 1, diagnostics scripts 3). The ASan B corpus
  names `tests/compiler/run/Tests.pw`, so one instrumented compile still
  covers the moved sources (not run here: the ASan profile is blocked
  by com-8g8d; on LLVM 22 the internal ASan gate passes three members of
  `run/Tests.pw` and one internal harness).
- **Global module control.** One harness build serves the four modes; each
  split module is still compared with the target of the harness the CLI
  emitted.
- **Independent checks.** The 63 groups of checks that ran one after another
  after the internal gate are units of `tests/harness/normal-checks.sh`, run
  JOBS-wide through xargs beside the case phases and the internal gate, with
  the default SIGINT/SIGQUIT the foreground had; a unit without its result is
  a failure. Each phase and unit prints its wall seconds on stderr.
- **Watch.** Every member and every individual internal case runs under
  `scripts/support/watch-command.py` (the 60-second progress rule); a case
  with a manifest `timeout` keeps that wall limit instead. A member that
  panics exits 134 (128 + SIGABRT) under the watch.
- Controls: `tests/tooling/test-internal-harness-gate.py` (a member that
  panics fails alone while the other members keep their results; wrong stdout
  and exit under their own names; a program that does not build fails each
  member with `program:<stage>`; a main that does not dispatch exactly the
  declared members fails the manifest) and `tests/tooling/test-normal-checks.py`
  (unit listing, unknown unit, merge, launch signals). The controls that cut
  blocks out of `test.sh` (dispatch, required goldens, capture-limit
  registration) follow the moved text.

### Runs (same failing set)

| Run | Compiler | Wall | Failing |
|---|---|---|---|
| `20261214T003303-test-fb0dfa` (before) | `c0cb9fd76` | 85.3 min | 196 |
| `20261216T222634-test-a8d348` (after) | `HEAD` of this task | 24.2 min | 196, the same set (moved tests under their new names) |
| `20261216T180525-test-bab1ac` | before the review fixes | 26.8 min | 196, the same set; an orphan process of the author loaded the machine |
| `20261216T173854-test-94853d` | before the launch fix | 24.4 min | 197: `lazy-cli`, whose SIGINT the background launch ignored |

Phases of the after run (wall seconds, the checks overlap them): setup and
tooling controls 121, run 576, internal gate 459, panic 14, reject 113, part
33, partreject 8, checks still running after the phases 122. Longest units:
`ready_local_plan_owner` 1007 (eight scripts in one group), program
preparation 564, self-host measurement 332, compiler callback 263, source
entry ABI 227.

### Each measure alone (same compiler source, JOBS=8, idle machine)

For the first three rows before is the test code of `9d3955ef5` and after is
`HEAD`; each step ran alone, one after another, and the before failing sets
(internal 5, moved 12) are those of the after run of the suite under the new
names. The checks row runs the units of `HEAD` one at a time (the serial tail
of before, in a fresh runtime directory) and eight-wide; both fail the same
three units (`program_preparation`, `registration`, `source_graph_programs`).

| Measure | Before | After |
|---|---|---|
| Internal harnesses (205) | 966 s, one build per harness | 267 s, five programs and the single builds |
| Moved run/panic fixtures (350) | 1,095 s, one compile per fixture | 99 s, one program |
| Global module control | 125 s, four builds | 53 s, one build |
| Independent checks (63 units) | 1,995 s one after another | 857 s eight-wide, overlapping the phases in the suite |

Where the rest goes: the run phase (about 10 minutes for 1,494 cheap
fixtures and 23 compiler-importing ones) and the internal gate (about 8
minutes, mostly the five combined programs and sixteen single builds, now
under the load of the concurrent checks); the unit `ready_local_plan_owner`
is the longest single path.

Independent review (`15f52a57d..1500020af`, then the fixes up to
`8b35d7a70`) asked for the 60-second rule on every case, the global module
header comparison, the time of each measure, the open references to the moved
tests and the ASan B corpus; all are in, and the review found the Completion
met at `8b35d7a70`.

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
