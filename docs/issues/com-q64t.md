---
id: com-q64t
status: in_progress
deps: []
links: []
created: 2026-12-17T01:52:10Z
type: task
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Run the private Ready controls as members of one Backend test program


## Problem

The unit `ready_local_plan_owner` of `tests/harness/normal-checks.sh` is the
longest path of the normal suite (1,007 s in `20261216T222634-test-a8d348`).
Its four architecture scripts only read source text. Its four codegen
scripts, `tests/compiler/codegen/test-ready-{local,closure,witness,async}-plan.py`,
are copies of one script that differ in the appended main: each copies `src/`,
appends `codegen/Ready<Kind>PlanMain.pw` to `src/Backend.pw` so the main reads
Backend's private declarations, compiles the whole compiler, links it with
`llvm_link.py` at `-O2` as one module (single-threaded code generation), runs
it and expects `ok`. Measured on an idle machine from the stage outputs: about
8 s compile, 5 s native backend, 36 s IR optimization, 99 s code generation,
under 1 s run; about 150 s each, four builds of the same snapshot.

The internal harness gate already builds this shape once: a program with an
`owner` appends its members to one private copy of `src/<owner>.pw` and links
at `-O0` ([com-lzio](com-lzio.md#adopted-shape-user-2026-12-17)). No program
has the owner Backend yet.

## Guarantee and Scope

- The four mains become members of one program, `codegen/BackendTests.pw`
  with owner `Backend`: `main` becomes `test<stem>()`, and each member keeps
  its own process, stdout (`ok`), empty stderr, exit status and result line.
- The four codegen scripts and their unit lines are removed; the manifest
  declares the members instead of listing the mains as consumed by those
  scripts. The four architecture scripts stay as they are.
- What the controls assert does not change. The scripts' own snapshot hash
  checks are replaced by the runner's private copy (the live tree is a
  validation input the standard entry records).
- Excluded: `codegen/Tests.pw` (its members use only public API and stay
  without an owner); other units of the suite.

## Scenarios

This is a refactor of the test form (TDD table: behavior-preserving).

- Each of the four members passes on `HEAD` with `ok` and empty stderr, as the
  script did (GREEN on the same compiler).
- A member that panics fails alone; the other members keep their results
  (existing runner control `tests/tooling/test-internal-harness-gate.py`).
- The registration check accepts the new program and members and no longer
  names the removed scripts.
- The 60-second progress rule covers the build and every member.

## Completion

Members pass; the removed scripts leave no reference; the unit's time and the
program's build time are recorded; `./validate test` keeps the failing set of
`20261216T222634-test-a8d348`; independent review.
