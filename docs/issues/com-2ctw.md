---
id: com-2ctw
status: in_progress
deps: []
links: []
created: 2026-12-17T12:40:43Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Run each normal case inside a long-lived Python worker

## Problem

Each normal case (`tests/harness/case-phase.sh --worker`) starts several Python
processes: `normal_case_artifacts.py` begin and finish, `watch-command.py` for
the compile and the run, `native_build.py` for the link, and
`compiler_failure_result.py` for a reject. Each costs about 40 ms; on an idle
machine a run case spends about 0.19 s on them against 0.13 s compile and
0.05 s link. Over about 2,900 cases (run, reject, part, partreject, panic) that
is about 500 CPU s in `20261217T121223-test-9cc8e4`, where the suite is close to CPU-bound.

## Guarantee and Scope

- `scripts/support/normal-case-dispatch.py` keeps its workers; each case is
  one Python process (`scripts/support/normal_case_worker.py`) that runs its
  steps by calling the same supervision, artifact and classification code as
  functions. A case keeps a process of its own: a fault of the harness code
  while it handles one case ends that case only, and the dispatch keeps
  reporting it as that case's missing result. A worker that runs many cases
  would also save the one interpreter start per case (about 40 ms) but would
  let such a fault take the cases after it; that is not done.
- Every case keeps its steps, watch (60 s without progress), artifacts, result
  line and classification; the dispatch keeps owning unexpected worker exits
  and missing or malformed results.
- Excluded: the compiler and clang invocations themselves; check units.

## Scenarios

Behavior-preserving change of the harness.

- The existing tooling controls (`test-normal-dispatch.py`,
  `test-normal-artifacts.py`, `test-runner-exit-status.py`,
  `test-compiler-failure-result.py`) pass unchanged or with the worker entry
  they name updated.
- A stalled, crashing or signalled case is still reported as before.

## Completion

The suite keeps the failing set of `20261217T121223-test-9cc8e4`; per-phase times recorded; independent
review.
