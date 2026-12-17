---
id: com-pvhd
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

`scripts/support/llvm_link.py`: `compiler_backend(config, output, sanitize,
shared)` builds at `output` as before; with `shared=True` (the seven scripts and
the internal gate) and no sanitizer it instead copies the suite's archive to
`<output>.a` when the record `PLEW_COMPILER_BACKEND` names was built from the
same source root, resolved llvm-config and clang environment.
`--shared-compiler-backend CONFIG OUTPUT` applies the clang environment, builds
the archive and writes `OUTPUT.json`. `tests/harness/test.sh` starts that build
after the runtime object, beside the setup checks, stops it from its exit trap
until it is reaped, and exports `$RUNTIME_DIR/backend.json` before the check
units start; a failed build prints one line and exports nothing, so each caller
builds its own. `tests/README.md` describes it.

- Alone, idle (first version): the shared build takes 6 s;
  `test-direct-array-classifier.py` passes with it in 14.3 s (20.1 s building
  its own).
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
  `failing:` lists). `clang++` processes 100 → 70 (summed wall 453 s → 346 s), about ten
  three-file builds fewer by count where seven net were expected (eight
  callers take the shared one built once); the rest is the self-host
  measurement unit's own builds, whose number varies between runs. At about 6 s
  of CPU per build idle this is about 40 to 60 CPU s per suite. The suite time moves by more than that between runs (15.4 to
  16.4 min with this change), so the saving is not visible in it.

Re-review of the fix (`3b27f7492`, `6f133a48e`): findings 1 to 3 resolved,
finding 4 mostly; no blocker. Applied: this Result's description and build
count. Not applied: the exit trap stops only the `llvm_link.py` process, so a
bare `test.sh` that exits early can leave its supervisor and `clang++` running
for up to about ten seconds (`./validate` stops the group); the failed build's
stderr is not printed. The sanitized and mismatched-identity paths are checked
by reading the source, not by a test.
