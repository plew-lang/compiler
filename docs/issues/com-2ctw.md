---
id: com-2ctw
status: closed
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

## Result

Reason: resolved, in `ece471cca` and `15619b87b`. `tests/harness/case-phase.sh
--worker` execs `scripts/support/normal_case_worker.py PHASE SOURCE`, which
runs the steps of the shell worker in one process: the artifact receipt
(`normal_case_artifacts.begin`/`finish`), each compile and run under
`process_watch.run` (the `watch-command.py` bound), each link with the clang
progress of `native_build.py`, and a reject through
`compiler_failure_result.run_compiler` under the same watch, with the shell's
redirections done by descriptor for the step. Goldens and outputs are still read
through `cat`, as `$(cat ...)` read them: the golden read controls inject
their faults there. A signal that stops a step is handed to the worker
(`process_watch.run(forward_signal=True)`), which then exits 128+n without a
result line and leaves its receipt pending, as the shell that the signal ended
did; the first version forwarded it for every caller, which turned an
interrupted step of other callers into `KeyboardInterrupt`
(`test-native-build-watch.py` caught it, `20261217T150932-test-cbd1f1`), and
was narrowed.

Controls updated with the worker they copy: `test-normal-dispatch.py`,
`test-runner-exit-status.py`, `test-required-goldens.py`,
`test-rejection-domains.py`; `test-capture-limit-registration.py` checks the
worker's source-rejection postcondition instead of the shell's flag.
`test-registration.py` follows a support script a profile runs (it reaches
`codegen/test-array-release-count.py` through the worker), with a self-test of
it.

Idle, on the same 40 run fixtures one after another: 0.401 s a case before,
0.277 s after, the same results.

| Phase | `20261217T144332-test-70295a` (before) | `20261217T152418-test-ff76a6` (after) |
|---|---|---|
| setup | 81 s | 59 s |
| run | 348 s | 253 s |
| internal | 359 s | 407 s |
| reject | 92 s | 51 s |
| panic, part, partreject | 5, 12, 6 s | 3, 7, 4 s |
| Suite | 15.1 min | 13.1 min |

The internal phase grew because the check units that ran beside the shorter
case phases now run beside it. The suite kept its 196 failures.

Independent review: the worker matches the shell worker on every normal path
(steps, supervision, scratch files and contents, receipts, result lines and
exits, checked side by side on 66 scenarios plus byte-level cases with fake
tools). Required, both fixed: a hangup during a step was absorbed by the step's
supervisor and the case published `FAIL ...(exit:125)` (the worker now leaves
SIGHUP to its default action, which ends it as it ended the shell), and a
cancellation during the grace of a stall was lost (the forward now precedes
the stall's return); `agents/execution.md` named `watch-command.py` for the
normal case workers. Added, as the review asked: `test-normal-dispatch.py`
cancels a worker inside a step with TERM, INT and HUP for run and reject and
requires 128+n (death by HUP), no result line, a pending receipt and the step's
process reclaimed; with the forward removed, TERM and INT fail it.

Differences kept, recorded here: a fault of the harness or of a fixture that
used to fail the step now ends the worker with a traceback and no result line,
which the dispatch reports as the case's missing result (an unset `PLEWC`, an
unreadable `.in`, an unwritable `PLEW_WATCH_EVENTS`); a compiler that cannot be
started in a reject case ends its step as `state=error` instead of the
classifier's message (same label, `classification=125`), as the run cases'
compile already did; a part binary writes its stdout to a file of the scratch
instead of a pipe (the runtime does not inspect it); `cat` reports a missing
golden by its absolute path; a cancelled worker exits 128+n instead of dying
by the signal, which the dispatch, stopping the whole group, does not
distinguish.

With these fixes, `20261217T155616-test-25baaa` (compiler `450b3b560`): 13.0 min,
the same 196 failures, the six cancellation controls pass.
