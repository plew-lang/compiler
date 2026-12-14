---
id: com-8g8d
status: open
deps: []
links: []
created: 2026-12-14T00:13:36Z
type: bug
priority: 1
assignee: Koji Murata
tags: [tooling, verification]
---
# Report progress through the raw compiler preparation of the ASan gate


## Problem

`./validate asan` stops as `stalled` on `feature/source-aggregate-facts`
(`36ddd6736`) before the gate reaches its later phases. Two runs stop at the
same place with 150 failures counted so far:
`20261213T213653-asan-34bd41` (other work ran beside it) and
`20261213T233740-asan-c33138` (alone on the machine, 25 minutes).

The worker that stalls is not a corpus case. `tests/sanitizer/asan-schedule.py`
overlaps the compile corpus (B) with `tests/sanitizer/asan-ownership.py
--prepare`, which links the raw compiler with clang under
`scripts/support/trace-command.py`. In the second run that clang process ran
944 seconds; its pass-execution counter advanced 455 times, with silent gaps of
28, 31 and 37 seconds, and then stayed at 2,505,033 for 60 seconds, so the
monitor ended the run. The seven corpus workers it took down were progressing
(last change 0 to 4 seconds before the end).

The standard ASan gate last completed its A and B phases at `0048900d6`
(com-385s); since then no run of the whole gate has ended, so the phases after
B (run corpus, ownership, and the internal entries com-lcu9 added) are executed
only by direct calls.

## Guarantee and Scope

The preparation of the raw compiler reports meaningful progress at least every
60 seconds for its whole duration, from a counter that follows the work clang
is doing (code generation and linking included), or it is split so that no
silent stage exceeds the limit. The limit, the corpus and the instrumentation
order of the gate are unchanged.

Decision owner: the progress contract of `agents/execution.md` and the ASan
schedule. Path: `asan-gate.sh` -> `asan-schedule.py` -> `asan-ownership.py
--prepare` -> `trace-command.py` -> the run monitor of `./validate`.

## Questions before the repair

1. Which clang stage is silent at the stall (after the last pass execution:
   instruction selection, object emission or the link), measured on the stalled
   command alone.
2. Whether the silence grew with the compiler input or with the load of the
   overlapped corpus (run the preparation alone and with B).

## Excluded

The 150 failures of phase B, which follow the normal suite; relaxing the
60-second rule or removing the overlap without a measurement.

## Completion

`./validate asan` ends with a final summary on the current candidate; the
preparation shows no gap above 60 seconds in a run with the corpus beside it;
the answer to both questions is recorded; independent review.
