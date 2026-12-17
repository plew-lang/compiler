---
id: com-pvhd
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
# Build the shared compiler backend archive once per normal suite

## Problem

`llvm_link.compiler_backend()` compiles `native/llvm_backend.cpp`,
`native/compiler_callbacks.cpp` and `native/compiler_execution.cpp` with
`clang++ -std=c++17 -O2` (about 12 s each) and archives them. In the normal
suite seven check scripts call it on their own (`frontend/test-existential-witnesses.py`,
`frontend/test-existential-interfaces.py`, `frontend/test-private-frontend.py`,
`codegen/test-mid-statement-append.py`, `codegen/test-existential-mid-signature.py`,
`codegen/test-existential-endpoint-preflight.py`,
`codegen/test-direct-array-classifier.py`) besides the internal harness gate,
so the same three objects are compiled eight times. In `20261217T121223-test-9cc8e4` the suite ran 34
`clang++` compiles of 11 to 14 s (416 s); about 250 s of them are these
repeats. The C runtime is already built once in setup (`PLEW_RT`).

## Guarantee and Scope

- The normal suite builds the archive once in setup, with the same sources,
  flags and selected LLVM, and every caller above (and the internal gate) links
  that archive; run alone, each script still builds its own.
- A caller that asks for another variant (`sanitize=True`) does not take the
  shared archive.
- Excluded: scripts that compile the backend with other flags
  (`test-compiler-callback.py`, `test-session-jit.py`, `test-physical-signature.py`,
  `test-global-modules.py`, `test-orc-lazy.py`, `test-direct-object.py`,
  `test-thinlto-object.py`, `test-native-orc-watch.py`): their flags are part of
  what they check; ASan gate.

## Scenarios

Behavior-preserving change of the harness.

- Each caller passes with the shared archive and alone.
- A sanitized request builds its own archive.
- One suite run compiles each of the three sources once (`worker-events.jsonl`).

## Completion

The suite keeps the failing set of `20261217T121223-test-9cc8e4`; the removed compiles and the suite time
are recorded; independent review.
