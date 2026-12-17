---
id: com-siw1
status: open
deps: []
links: []
created: 2026-12-17T12:40:43Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Measure whether internal gate links need machine-pass detail

## Problem

The internal harness gate links each combined program with
`-mllvm -debug-pass=Executions` so that its silent machine-code generation
reports progress to the 60 s watch (`tests/compiler/test-internal-harnesses.py`).
In `20261217T121223-test-9cc8e4` these links took 60 to 160 s each under load. For the program
preparation program (com-k76d) the same detail doubled an `-O0` link (11 s to
22 s) while the silent interval without it was about 11 s. `tests/README.md`
requires the detail only for an actual gap the watch cannot otherwise see.

## Guarantee and Scope

- Measure each combined program's link with and without the detail on an idle
  machine: time, and the longest interval without a progress event.
- Keep the detail for a program whose silent interval is not well within the
  watch (state the margin used); drop it for the others and record why.
- Excluded: deadlines (the watch stays 60 s), other build stages.

## Scenarios

- A program whose silent interval is within the margin links without detail
  and still passes in the suite.
- A program over the margin keeps its detail.

## Completion

Measurements and the decision recorded; the suite keeps the failing set of `20261217T121223-test-9cc8e4`;
independent review.
