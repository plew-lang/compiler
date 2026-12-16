---
id: com-lzio
status: open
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

The harnesses are expensive because every one imports the compiler: each
build compiles most of the compiler source again (about 21 CPU seconds per
harness; running the built program takes almost nothing). Eighty are appended
to `Frontend`, five to another owning module, 120 are standalone programs.

Decided (user, 2026-12-17): the present time is accepted for now, and this
task follows com-lcu9 directly, before com-kq6m.

## Guarantee and Scope

The normal suite takes measurably less wall time on the development machine
with every assertion it makes today: no case, harness, scenario or control is
dropped or moved out of the profile, each harness keeps its own result line,
and the 60-second progress rule holds.

Decision owner: the test rule of `tests/README.md` and the internal harness
runner. Path: `./validate test` -> `tests/harness/test.sh` -> phase runners.

## Order of work

1. Record the wall time of each phase of the profile (the fixture phases, the
   internal gate, each registered script), so that the measures are chosen
   from the whole 85 minutes and not only from the part com-lcu9 added.
2. Candidates, to be measured before one is adopted:
   - More workers for the internal gate. `./validate test` fixes four workers
     on eight CPUs; the reason for four (the progress rule under load, 16 GB of
     memory) is to be confirmed, then the gate measured with more.
   - One program per owning module for the harnesses appended to the same
     module (80 on `Frontend`): one build instead of eighty. Needs a result per
     harness when the combined program does not compile (fall back to the
     single builds) and a rule for the names the harnesses share.
   - The same for the 120 standalone harnesses; a larger change, each has a
     `main` of its own.
3. Not candidates: running the internal tests only in CI (they would be seen
   broken only at integration, the state com-lcu9 removed); rebuilding only
   changed harnesses (every harness depends on the compiler source, so a
   compiler change invalidates all).

## Question at the start

The target: back to the time before the gate (about 54 minutes), or a figure
chosen from the measured phases.

## Excluded

What the tests assert; the ASan profile and its stall
([com-8g8d](com-8g8d.md)); the self-host measurement.

## Completion

The per-phase times are recorded; each adopted measure has its time before
and after on the same source and its failing set unchanged; a control shows
that one harness that fails to build still gets its own result line; the test
rule and the runner's documentation describe the adopted form;
`./validate test`; independent review.
