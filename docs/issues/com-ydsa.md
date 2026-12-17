---
id: com-ydsa
status: closed
deps: []
links: []
created: 2026-12-17T13:36:09Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Start internal gate members as soon as their program is built


## Problem

`tests/compiler/test-internal-harnesses.py` (around line 523) submits the six
program builds, then the standalone harnesses, then each program's members only
after waiting for the builds in declaration order. In
`20261217T131115-test-71be8c` (internal phase 434 s) `run/Tests` was built at
194 s but its members started at 289 s, after the standalone harnesses; the
members of every program queue behind them and behind the slower builds before
them.

## Guarantee and Scope

- A program's members are submitted when that program's build ends, whatever
  the order of the builds, without changing what a member, harness or build
  runs, the worker count, or the result lines and counts.
- Measure the internal phase before and after.
- Excluded: build order and contents; the check units beside the gate.

## Scenarios

Behavior-preserving change of the runner's scheduling: every harness and member
still runs once and reports once, a failed build still fails its members, the
runner controls (`tooling/test-internal-harness-gate.py`) pass.

## Completion

The internal phase time recorded; the suite keeps its failing set; independent
review.

## Result

Tried in `f39474272` (a free worker took a ready member before a standalone
harness; members were queued when their own build ended) and reverted.

| Internal phase | Members of the programs | End |
|---|---|---|
| Before, `20261217T131115-test-71be8c` | 289 to 434 s | 434 s |
| With the change, `20261217T133846-test-76bc17` | 170 to 313 s | 433 s |

Reason: investigated (no change kept). Measured on compiler `3b27f7492`
(before; its gate differs from `6f133a48e` only in a comment) and `f39474272`
(after); the two runs' inputs differ only in `test-internal-harnesses.py`. Both
ran the gate with four workers; the suite kept its 196 failures (16.4 min).

The members started two minutes earlier, and the work they displaced moved
after them: the standalone builds ended at 402 s, and the last 31 s were the
three checker harnesses (`mid/DeclarationAccess`, `DeclarationIteration`,
`DeclarationLocalAccess`, whose children the worker events do not record).
Before, the last 18 s were one `CheckedProgramTests` member. The phase is CPU
bound: the gate's four workers share eight cores with the check units, so the
members slowed by about 16 % while overlapping the units' `clang++` and `opt`
(harness and member process time 325 s before, 377 s after, 1014 processes
each), and the displaced standalone compiles sped up by about as much. The order
moved the load, not the total. Starting the longest single items first could
shorten the idle tail of one worker, by an estimated 5 to 13 s, within the run
to run variation of about a minute; a scheduler with no measurable gain is not
kept, and the FIFO order stays. Shortening the phase needs less work (com-jslk,
com-z8aw).

Independent review: the revert restores the file exactly, the windows, phase
times, failing set and the 16 standalone harnesses are right. Required: record
the closing reason, revisions and review here, and update the worklog (both
done; the issue had been closed before the review, its closure stands with
this record); the end of the phase was the checkers, not the builds, and the
workers were idle at the tail (explanation corrected above). Noted without
action, as the change is reverted: the tried scheduler counted queued builds as
running, which delayed the members of the small programs to 170 s.
