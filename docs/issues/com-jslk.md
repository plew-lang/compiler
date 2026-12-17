---
id: com-jslk
status: in_progress
deps: []
links: []
created: 2026-12-17T13:15:44Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Test the internal gate runner without building a production program


## Problem

`tests/tooling/test-internal-harness-gate.py` (`runner()`, around lines
108-160), a check unit of the normal suite, checks that the runner builds one
combined program and one harness by building the real `frontend/Tests.pw`
program, the second-largest internal gate program, once more per suite. In
`20261217T121223-test-9cc8e4` that was a compile of about 90 s and a link of
134 s under load (about 10 s and 59 s idle) beside the gate's own build of the
same program; `20261217T124418-test-ed345d` shows the same pair.

## Guarantee and Scope

- The runner controls keep checking what they check (one build per program,
  members run once it is built, the result lines and counts) with a program
  whose build does not include the compiler, unless a control needs the
  compiler itself; such a control is named here with its reason.
- Excluded: the gate's own programs and what they test.

## Scenarios

Behavior-preserving change of a tooling control: each control keeps its
assertions and detects the same runner faults (checked by breaking the runner
in a scratch copy where a control's detecting power is in question).

## Completion

The control's time before and after; the suite keeps its failing set;
independent review.
