---
id: com-fctp
status: closed
deps: []
links: []
created: 2026-12-03T09:24:03Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [verification, tooling]
---
# Keep the capture-limit registration probe isolated from sibling ASan profiles

## Contract and RED

`tests/tooling/test-capture-limit-registration.py` constructs a temporary
minimal ASan B tree and verifies the real scheduler chooses the instrumented
compiler for the 24 closure-capture limit probes. It expects correct Limit
reports to pass and wrong Source or sanitizer reports to fail. Since
`35f094467` registered the separate call-inference private profile in ASan B,
the same scheduler also attempts to run that profile in the temporary tree.
The harness is absent there. The otherwise passing Limit case then exits 1
after `FAIL call-inference-private compile` with file-not-found.

This failed both in ordinary suite `20261203T080255-test-90c39f` and in a
standalone run of the Python test. The real instrumented private profile
already passed on the fixed candidate (see [com-ezrk](com-ezrk.md)).

## Completion

Make the scheduler probe account explicitly for the sibling profile while
preserving its checks for compiler selection, 24 resulting cases, and all
three outcome classes. Preserve real ASan B discovery and mandatory failure
propagation for both profiles. Verify the standalone test and the ordinary
suite, with independent review of test fidelity. No change to compiler or
closure-capture rules.

The standalone registration probe passed with the actual B worker and
controlled sibling profiles. Its five scenarios retain the 24-capture checks
and independently exercise a failure of either sibling profile with otherwise
clean capture output. Ordinary suite `20261203T101926-test-b6bc0d` passed
both capture registration and capture limits with unchanged inputs.
Independent review confirmed worker selection, exit propagation, and
ordinary discovery at `55a8fbd0d`. Resolved.
