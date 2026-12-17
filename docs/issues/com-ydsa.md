---
id: com-ydsa
status: in_progress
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
