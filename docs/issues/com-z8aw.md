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
