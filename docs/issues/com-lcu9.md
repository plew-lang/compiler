---
id: com-lcu9
status: open
deps: []
links: []
created: 2026-12-13T05:12:58Z
type: task
priority: 2
assignee: Koji Murata
tags: [tests, frontend, verification]
---
# Put the manual compiler tests under a gate and triage their current failures


## Problem

`tests/compiler/{frontend,codegen,mid}` holds 251 internal tests that the normal
suite (`tests/harness/test.sh`) does not run. Each is executed by hand from the
procedure in its README, so a source change that invalidates one is not seen.
Two findings in [com-yeua](com-yeua.md#existing-lowering-producers) came from
this: eight tests kept a Source expectation that the lowering refusal rule had
changed, and several documented modes were failing before that change.

A plain build-and-run of every test at compiler source `b51b28f19`
([baseline](../../../evidence/rejection-domains/diagnostic-domain-implementation/manual-compiler-test-baseline.json))
gave 102 tests that build, 127 that do not compile and 22 that do not link with
that procedure; 28 of the 102 have an invocation that exits nonzero or prints
`0`. The plain procedure is not the documented one for part harnesses,
runner-driven tests and tests that take file paths, so those counts are
candidates. Documented modes that fail with the documented arguments, and
failed the same way at `4b1596d74`:

| Test | Mode | Result |
|---|---|---|
| `ImplProjectionBoundOrigin` | `recovery` | panic: an unrelated impl borrowed the previous impl's clauses |
| `ImplProjectionBoundOrigin` | `receiverRecovery` | panic: the partial implementation unexpectedly succeeded |
| `ImplProjectionBoundOrigin` | `signatureAdmission` | panic: the value adapter admitted a different trait instance |
| `AuthoredSignatureAdmission` | `roles` | panic: demand-role exclusion control was not exercised |
| `AuthoredSignatureAdmission` | `valueSlots` | panic: called unwrap on an Err Result |
| `QualifiedTypePathEdges` | `precedingExtension`, `precedingTrait` | prints `0` |

Whether each is a stale expectation or a compiler regression is not known.
`ProjectionBoundContextControls recovery` was one of them and was stale: since
`9f8373f7f` lowering retains a short projection without a trait source
unselected. The first two rows above read the same way; the others are not
inspected.

The `recovery` and `receiverRecovery` modes of `ImplProjectionBoundOrigin` also
require `FailureDomain.Source` from a caller-built `ImplAst` passed to the
public `lowerImpl`. The panic above hides it. Under the declaration rule in
[diagnostics](../design/diagnostics.md) that refusal is Unclassified, so the
repair of those modes changes or removes the Source expectation as well.

## Guarantee and Scope

Every manual compiler test either runs in a gate that fails when it fails, or
is removed with the reason recorded. Each test declares its invocations and
expected results in a form the gate reads, instead of prose. Each failure in
the baseline is classified as a stale expectation, a compiler defect with its
own issue, or an invocation the plain procedure got wrong.

## Excluded

Changing what the tests assert beyond bringing a stale expectation back to its
original intent, and the fixture suite.

## Completion

Record the documented invocations of every test from the READMEs. Run them at
the current source and classify each failure. Choose where the gate runs and
its cost, with the build time of a harness that imports the compiler measured.
Repair or remove each test, run the gate green, and obtain an independent
review.
