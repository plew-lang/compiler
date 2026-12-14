---
id: com-yumg
status: open
deps: []
links: []
created: 2026-12-14T00:13:36Z
type: task
priority: 3
assignee: Koji Murata
parent: com-ujmx
tags: [tests, tooling, verification]
---
# Derive test registration from one executed registry and give tests a designed observation surface


## Problem

com-lcu9 made every committed test run in a standard profile and added a
structural check (`tests/tooling/test-registration.py`). Its independent review
found that the check and the gate rest on three mechanisms that are weaker than
what they stand for:

- **Reachability is read from text.** A script counts as registered when a file
  of `tests/harness` or a registered script names it. The check ignores
  comments, docstrings and its own text, but a name inside any other string
  still counts, and nothing proves the profile executes the call.
- **`consumed` and `enumerated` are self-declared.** The manifest says which
  consumer reads an input; the check verifies only that the consumer's text
  names the file or the directory.
- **Adapters edit a copy of product source.** A harness that needs an
  observation point (a counter, a guard, access to a private store) gets lines
  inserted next to an anchor line of a product body. A moved anchor fails the
  harness, but the compiler under test is a modified one.

## Guarantee and Scope

Registration and execution are one declaration: each profile iterates a
machine-readable registry of its tests (script, arguments, the inputs it
reads), so a test that is declared is executed and a test that is not declared
does not exist for the profile; the structural check compares the tree with
that registry instead of searching text. Observation points that tests need
are a narrow test-only surface of the owning module (stated in the design)
instead of inserted lines, or the contracts are reformulated so that they need
none.

Decision owner: the verification design (`docs/design/verification.md`) and
the test rule in `tests/README.md`. Path: registry -> profile runner -> result
lines -> `./validate` summary.

## Excluded

What the tests assert; the fixture phases (`run`, `reject`, `part`, ...), which
already enumerate their directories.

## Questions before implementation

1. The shape of the registry for scripts with profile-specific arguments
   (`test.sh` and `asan-gate.sh` pass different options to the same script).
2. Whether inputs are declared by the consumer and verified against what it
   opens (a recorded read set), or kept as declarations.
3. For each of the seven adapters of `tests/compiler/internal-harnesses.json`:
   a test-only surface of the module, or a contract that can be observed
   without it.

## Completion

A design section answers the three questions and is reviewed; the profiles run
from the registry; a control shows that an undeclared test and a declared but
unexecuted test both fail; the text search is gone from the structural check;
independent review.
