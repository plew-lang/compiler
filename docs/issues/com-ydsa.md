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

The members started two minutes earlier, and the standalone harness builds
they displaced (about 16 compiles and links) ran after them until 433 s
instead: the workers were busy throughout and the work did not change, so the
order moved which work ends the phase, not when it ends. The suite kept its
196 failures (16.4 min). A scheduler with no measured gain is not kept; the
FIFO order stays. Shortening the phase needs less work (com-jslk, com-z8aw), not
another order.
