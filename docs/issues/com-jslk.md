---
id: com-jslk
status: closed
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

## Result

Reason: resolved, in `0a3f8ee5f`. `tests/compiler/frontend/GateControl/Tests.pw`
is a combined program that does not import the compiler, with five members
(`Passes`, `PrintsOther`, `ExitsOther`, `Panics`, `RunnerFault`), all printing
one line or panicking. The control declares them in its scratch manifest with
the expectations each runner control needs (a pass, a wrong stdout, a wrong
exit, exit 134, a runner `ValueError` from an argument with a NUL byte); the
anchor harness of the adapter control, the build-failure control and the
dispatch control are unchanged. No control needs the compiler: what they check
is the runner's reporting of a member, not what a member tests.

The panic member panics explicitly: `argAt` of a missing argument returns an
empty string, it does not panic.

| | Unit `internal_harness_gate` | Internal phase | Suite |
|---|---|---|---|
| Before, `20261217T133846-test-76bc17` | 184 s | 433 s | 16.4 min |
| After, `20261217T140748-test-558f92` | 3 s | 396 s | 15.4 min |

Idle, the control takes 7.6 s, mostly the backend archive it builds without the
suite's shared one. The suite kept its 196 failures; registration accepts the
new directory (its one failure is the known `test-distribution.py`, com-0549).

Independent review: the runner faults it injected (a program built twice,
ignored exits, ignored stdout, a runner fault turned into a missing line,
members run after a failed build, one stem for all, no stem) are detected.
Required: four members printed the same line, so a runner that started one
member under another's name passed, which the old control (members with
different outputs) detected; each member now prints its own name, and a swap
of `Passes` and `ExitsOther` injected into the runner fails the control. Noted
as limits of both controls, unchanged here: a member submitted before its build
ends is detected only with several workers (the suite runs four); no member
checks stderr alone, so a runner that ignores stderr passes. Applied: the
program's comment says it does not import the compiler source.
