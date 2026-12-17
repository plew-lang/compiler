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

## Result

`scripts/support/llvm_link.py` splits `compiler_backend()` (the shared archive
when `PLEW_COMPILER_BACKEND` names a record built with the same resolved
llvm-config and no sanitizer is requested, otherwise its own build) from
`build_compiler_backend()`; `--shared-compiler-backend CONFIG OUTPUT` builds the
archive and writes the record. `tests/harness/test.sh` starts that build after
the runtime object, beside the setup checks, and exports the record before the
check units start; a failed build exports nothing, so each caller builds and
reports its own as before.

- Alone, idle: the shared build takes 6 s; `test-direct-array-classifier.py`
  passes with it in 14.3 s (20.1 s building its own); one internal harness
  (`--only codegen/ReturningModule.pw`) passes and its shared directory holds
  no backend objects; `tooling/test-native-build-watch.py` (another
  llvm-config) still builds its own and passes.
- First run, `./validate test` `20261217T124418-test-ed345d`: 15.4 min, the
  same 196 failures. Independent review then found that the check inside
  `compiler_backend()` also gave the archive to `link(with_backend=True)`
  (bootstrap, dev rebuild, `measure-self-host.py` with its frozen inputs, the
  `source_entry_abi` unit's ownership glue) and that the internal gate's saved
  `backend.json` pointed into the suite's removed runtime directory, breaking
  `--shared` reruns. Fixed: callers opt in with `shared=True` (the seven scripts
  and the gate) and receive a copy at their own output; the record also names
  the source root and the clang environment, and `--shared-compiler-backend`
  applies that environment; test.sh reads the record from a fixed path, reports
  a failed build and stops the build on exit; `tests/README.md` describes it.
- After the fix, alone: `test-direct-array-classifier.py` 14.5 s with a copy
  of the archive; the gate's `--only codegen/ReturningModule.pw` passes and its
  `shared/backend.json` names `shared/backend.o.a`; `test-native-build-watch.py`
  passes.
- `./validate test` `20261217T131115-test-71be8c` on `427a7af45`: 16.4 min
  (`20261217T121223-test-9cc8e4` 15.8 min), the same 196 failures (equal
  `failing:` lists). `clang++` processes 100 → 70 (summed wall 453 s → 346 s):
  eight backend builds fewer, about 6 s of CPU each idle, about 50 CPU s per
  suite. The suite time moves by more than that between runs (15.4 to
  16.4 min with this change), so the saving is not visible in it.
