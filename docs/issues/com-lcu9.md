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

`tests/compiler/{frontend,codegen,mid}` holds 251 `.pw` files. Scripts called
from a harness consume 29 of them and scripts that no harness calls consume 15.
The other 207, 205 of them with a `main`, have no script: each is executed by
hand from the procedure in its README, so a source change that invalidates one
is not seen. Two findings in [com-yeua](com-yeua.md#existing-lowering-producers)
came from this: eight tests kept a Source expectation that the lowering refusal
rule had changed, and several documented modes were failing before that change.

A plain build-and-run of every test at compiler source `b51b28f19`
([baseline](../../../evidence/rejection-domains/diagnostic-domain-implementation/manual-compiler-test-baseline.json))
gave 102 tests that build, 127 that do not compile and 22 that do not link with
that procedure; 28 of the 102 have an invocation that exits nonzero or prints
`0`. The plain procedure is not the documented one for part harnesses,
runner-driven tests and tests that take file paths, so those counts are
candidates. Documented modes that fail with the documented arguments, and
failed the same way at `4b1596d74`:

| Test | Arguments | Result | First failing commit |
|---|---|---|---|
| `ImplProjectionBoundOrigin` | `value recovery` | panic: an unrelated impl borrowed the previous impl's clauses | `9f8373f7f` (2026-12-06) |
| `ImplProjectionBoundOrigin` | `value receiverRecovery` | panic: the partial implementation unexpectedly succeeded | `9f8373f7f` (2026-12-06) |
| `ImplProjectionBoundOrigin` | `value signatureAdmission` | panic: the value adapter admitted a different trait instance | `b90fe4103` (2026-11-13) |
| `AuthoredSignatureAdmission` | `valueSlots` | panic: called unwrap on an Err Result | `b90fe4103` (2026-11-13) |
| `AuthoredSignatureAdmission` | `roles` | panic: demand-role exclusion control was not exercised | `e7294bc68` (2026-11-13) |
| `QualifiedTypePathEdges` | `precedingExtension`, `precedingTrait` | prints `0` | `de87d9bed` (2026-11-13) |

Each mode passed at the commit before the one named
([history](../../../evidence/rejection-domains/diagnostic-domain-implementation/manual-compiler-test-history.json)).
None of the four commits changed the test it broke; each changed the rule the
test controls and added fixtures or other tests for the new behavior.
`9f8373f7f` makes lowering retain a short projection without a trait source
unselected, so the two modes it broke hold a stale expectation, as
`ProjectionBoundContextControls recovery` did. Whether the five modes broken on
2026-11-13 hold a stale expectation or show a compiler defect is not decided.

The `value recovery` and `value receiverRecovery` modes of
`ImplProjectionBoundOrigin` also require `FailureDomain.Source` from a
caller-built `ImplAst` passed to the public `lowerImpl`. The panic above hides
it. Under the declaration rule in [diagnostics](../design/diagnostics.md) that
refusal is Unclassified, so the repair of those modes changes or removes the
Source expectation as well.

## How the tests left the gates

The test rule in [tests/README](../../tests/README.md#adding-or-changing-a-test)
requires a harness call for a new checker script and lets a diagnostic stay
manual when it says so. It does not require a manual diagnostic to be run again
after a later source change, and nothing lists the manual diagnostics an area
owns. Of the 205 tests without a script, 9 date from September 2026, 191 were
added between 2026-11-06 and 2026-11-30 and 5 on 2026-12-01, each beside the
change it controlled and executed then. The private frontend runner
(`test-private-frontend.py`, `35f094467`, 2026-12-03) put later internal checks
into the normal and ASan harnesses; no test without a script was added after
it, and the earlier ones were not moved. A harness that imports the compiler
takes 11 to 14 seconds to compile before linking.

Until 2026-10-25 an internal check was written as a run fixture that imports
the compiler (`use /Frontend`); 361 such fixtures are in the normal suite, 305
of them from September and October. The first manual test of November is
`2be873d02` (2026-11-06) in [com-yeua](com-yeua.md). Its README entry calls it a
"manual scoped TDD probe" that certifies nothing by itself, and names the
rejection lanes that read the failure domain as the gate still required. No
record states why a probe was chosen over a run fixture. What the records show:
the run lane executes a binary without arguments against one golden, and 62 of
the 205 tests select scenarios by argument; the probe imports the source, so its
RED and GREEN were taken on one fixed carrier without rebuilding the compiler;
and the reject lane held 680 known failures at that point. The repairs that
com-yeua exposed from 2026-11-06 on (trait cycles, type views, signatures) kept
the form. The probes then became the only control of contracts that the
rejection lanes cannot observe, such as Unclassified for a caller-owned entry.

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
