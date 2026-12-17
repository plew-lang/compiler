---
id: com-z8aw
status: in_progress
deps: []
links: []
created: 2026-12-17T12:40:44Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tests, tooling, verification]
---
# Move compiler-scale check probes into internal gate programs

## Problem

Check units still build their own compiler-scale programs: in `20261217T121223-test-9cc8e4`, 47 compiler
compiles of 8 s or more (843 s) and 34 long links (1,248 s) ran in one suite.
The longest units are `compiler_callback` 244 s, `lexical_call_access` 240 s
(still `--emit-object`, the `-O2` pipeline), `source_entry_abi` 231 s,
`private_frontend` 111 s, the four `existential_*_private` units about 45 s
each, `provided_source_endpoints_private` 47 s, `direct_array_classifier_private`
42 s and `mid_statement_append_private` 22 s. com-q64t and com-k76d moved such
probes to test functions of one program each.

## Guarantee and Scope

- One script at a time: its probe becomes a test function of an internal gate
  program (or of a program with the same owner and link), keeping every
  assertion, expected file and watch.
- A probe that needs another owner, its own link (no LLVM, sanitizer, other
  flags) or source edits a program cannot express stays a script; the reason is
  recorded here. A gate change for several owners in one program is a separate
  decision to bring to the user.
- Excluded: what each probe asserts.

## Scenarios

Behavior-preserving refactor of the test form, per moved script: its cases keep
their results, the removed script leaves no reference, registration accepts the
new members.

## Completion

Each moved or kept script recorded with its time; the suite keeps the failing
set of `20261217T121223-test-9cc8e4`; independent review.

## Result

Reason: resolved for the scripts a program can take; the others stay scripts
for the reasons below. Unit times from `20261217T140748-test-558f92` (before)
and `20261217T144332-test-70295a` (after, compiler `682ac8393`).

| Script | Disposition | Unit before → after |
|---|---|---|
| `frontend/test-existential-interfaces.py`, `frontend/test-existential-witnesses.py` | members of `FrontendTests.pw` (owner Frontend, same link), expected stderr files kept; scripts removed (`bbafde82c`) | 33 s, 35 s → removed |
| `codegen/test-existential-endpoint-preflight.py` | member of `BackendTests.pw` (`bbafde82c`) | 9 s → removed |
| `codegen/test-ownership-glue.py` (in `source_entry_abi`, 91 s idle through the production link) | member of `BackendTests.pw`, whose shared block declares the C functions it called (`682ac8393`) | `source_entry_abi` 234 s → 12 s |
| `frontend/test-lexical-call-access.py` | stays a script: its control deletes a line of `src/Codegen/Resolve/Record.pw`, which no adapter can express; its two probes are now IR linked at `-O0` instead of `--emit-object` (61 s each idle, now 13 s) (`359cb45bb`) | 244 s → 58 s |
| `frontend/test-private-frontend.py` | stays: the ASan gate runs its profiles instrumented (`--mode asan`), the ASan compile corpus runs them `compile-only`, and the capture-limit registration control classifies its profiles' exits | 85 s / 38 s |
| `codegen/test-mid-statement-append.py`, `codegen/test-direct-array-classifier.py`, `codegen/test-existential-mid-signature.py` | stay: owners `Mid/Build`, `Mid/Build` with an edit of `Frontend.pw`, `Mid/Instantiate`; no program has them, and a program of one member saves nothing | 9 s, 27 s, 32 s |
| `codegen/test-compiler-callback.py` and the other parts of `compiler_callback` | stay: each Plew host links its own C or C++ harness (`CompilerCallback.cpp`, `SessionJit.c`, `OrcLazy.cpp`) and the script judges files and runs beyond a member's stdout and exit; their only shared step is a `-O1` backend object, about 3 s idle each | 261 s |

Internal phase 396 s → 359 s; suite 15.4 → 15.1 min, with the 196 failures of
the earlier runs (the same set as `20261217T121223-test-9cc8e4`).
