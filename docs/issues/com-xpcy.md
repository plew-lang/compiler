---
id: com-xpcy
status: open
deps: []
links: []
created: 2026-12-18T07:55:27Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [tooling, verification]
---
# Remove the capture-limit check's temporary directory after each normal run


## Problem

`tests/compiler/frontend/test-closure-capture-limits.py:62` creates
`compiler/tmp/capture-limits-*` with `tempfile.mkdtemp` when no `--out` is
given, which is how the normal harness calls it, and never removes it. Each
normal run leaves one directory of compiler stdout/stderr captures: 35 were
present on 2026-12-18, the oldest from 2026-11-25. Found by the independent
review of com-kq6m.

## Guarantee and Scope

A normal run of the check leaves nothing under `compiler/tmp` once it ends, on
success, failure, timeout and cancellation alike. With `--out` the caller owns
the directory and it is kept, as today. Failure output that the harness
reports stays readable through the harness's own log.

## Excluded

Other scripts' scratch handling; the check's assertions.

## Completion

1. A tooling control shows that a run without `--out` leaves no directory,
   including when a mode fails or is cancelled.
2. The normal suite passes with the failure set unchanged, and no
   `capture-limits-*` directory remains after it.
