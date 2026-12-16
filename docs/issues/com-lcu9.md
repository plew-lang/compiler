---
id: com-lcu9
status: closed
deps: []
links: []
created: 2026-12-13T05:12:58Z
type: task
priority: 1
assignee: Koji Murata
tags: [tests, frontend, verification]
---
# Inventory the manual tests: gate the ones kept, remove the rest and retire the manual category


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
test controls and added fixtures or other tests for the new behavior. All
seven hold a stale expectation; none shows a compiler defect:

| Mode | Rule the commit changed | Expectation now |
|---|---|---|
| `QualifiedTypePathEdges` `precedingExtension`, `precedingTrait` | `de87d9bed`: the receiver owns its view sources and the projection row's own sources qualify the associated output | one view source on the receiver, none on the projection |
| `AuthoredSignatureAdmission` `roles` | `e7294bc68` (com-0cwy): a default expression is lowered in its own scope under the callable's scope | the default occurrence is in a `DefaultExpression` scope whose parent is the signature scope, never in the signature scope |
| `AuthoredSignatureAdmission` `valueSlots` | `b90fe4103` (com-30u1): the declaration sweep seals signature admission | a declaration lowered afterwards keeps its exact occurrences; reading its root is the Internal "authored signature has no admitted trait views" |
| `ImplProjectionBoundOrigin` `value signatureAdmission` | same seal | an impl the value adapter lowers afterwards gains no receipt with either trait instance; both reads are that Internal refusal. The source refusal of a different instance stays with `AuthoredSignatureAdmission wrong` |
| `ImplProjectionBoundOrigin` `value recovery` | `9f8373f7f` (met-2yhf): lowering retains a short projection without a trait source unselected | the unrelated impl lowers and its projection stays unselected, which a borrowed clause would have selected; the failing member of the partial impl uses a rule lowering still refuses (a trait view without its positional argument), Unclassified because the tree is caller-built |
| `ImplProjectionBoundOrigin` `value receiverRecovery` | same | the same failing member; the receiver-premise assertions are unchanged |

With these repairs every documented mode of the three tests prints `1` at
compiler source `b51b28f19`.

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

No committed test is manual. The inventory covers every `.pw` under
`tests/compiler/{frontend,codegen,mid}` and every checker under `tests/`
outside `harness/` that no standard profile (`test`, `gen`, `deps`, `asan`, the
self-host tooling gate) reaches, including the tooling probes that
[tests/README](../../tests/README.md) calls manual or scoped.

- **Kept:** a test that is the control of a contract the design still states.
  It runs in a standard profile that fails when it fails, with its invocations
  and expected results declared in a form the gate reads instead of README
  prose.
- **Removed:** a test whose assertion a gated test already makes on the same
  decision path (the gated test is named), whose contract or API no longer
  exists (the design text or commit is named), or that only observes an
  intermediate state of one increment that no contract names. The original
  intent is read from the adding commit and its task before deciding.
- **Failing:** each failure is a stale expectation brought back to the current
  contract, a wrong invocation, or a compiler defect with its own issue. The
  seven modes above are decided first.
- **Recurrence:** a structural check registered in the normal harness
  enumerates the same files and fails for one that no declared gate consumes.
  The test rule no longer has a manual category: a probe used only to take RED
  and GREEN for one increment stays in ignored `tmp/`, and a committed test is
  registered in the change that adds it.
- **Notes:** every statement that a test is manual, scoped or not picked up by
  the harness leaves the READMEs, test comments, design documents and the
  progress plan, together with the manual procedures the gate replaces.

Decision owner: the test rule in tests/README. Path: test file -> declared
invocations -> gate runner -> normal harness result -> `./validate test`
summary. Competing authority removed: the README procedures as the only record
of how a test runs and what it expects.

## Excluded

Changing what a kept test asserts beyond bringing a stale expectation back to
its intent; the fixture suite; ASan execution of the newly gated tests beyond
the profiles a test already documents; repairing a compiler defect the
inventory finds (its own issue owns it).

## Scenarios

1. A kept standalone harness: build once, every declared invocation runs, a
   wrong stdout, a nonzero exit or runtime stderr fails the gate.
2. A kept harness appended to a frozen owning module: same, with the module
   prefix unchanged.
3. A harness that fails to compile or link fails the gate; it is not skipped.
4. A file in the directories that no gate declares fails the structural check
   (control: add an undeclared file in scratch).
5. A declared file that is missing fails the gate.
6. The existing registered runners and their profiles keep their results.
7. Each removed test: the named gated control passes on the same path, or the
   named contract is absent from design and source.

## Cost

A harness that imports the compiler compiles in 11 to 14 seconds. Measure the
added wall time of the normal profile on the 8-CPU development machine with one
build per harness under the harness CPU budget. When that cost is not
acceptable, harnesses that share an owning module are combined into one program
as the private frontend runner does; assertions are not dropped for cost.

Measured: the 205 harnesses take 18 min 47 s with four workers (70 CPU
minutes, about 21 s each); the normal profile went from about 54 to 85
minutes. Accepted for now (user, 2026-12-17); [com-lzio](com-lzio.md) reduces the time
of the suite as the next task.

## Result

The table is [inventory.json](../../../evidence/manual-test-inventory/inventory.json)
(297 rows: file, adding commit, tasks, contract, decision, reason, gate, and
the gate result of the recorded run), built by `table.py` beside it from the
batch records under `batches/`. Twenty-eight rows have no task at this revision (the column follows the
issue store): their adding
commits touched no issue file and no issue names the file (most predate the
issue store); the contract is quoted from the design or the test itself.

- **Kept and gated:** 205 internal harnesses in
  `tests/compiler/internal-harnesses.json` (661 cases; 85 appended to an owning
  module, 10 with a declared adapter, 3 run by a checker, 1 also in the ASan
  profile),
  32 checker scripts called from `tests/harness/test.sh` or
  `tests/harness/asan-gate.sh` (one of them only after the open decision
  below), 42 consumed modules and inputs, and the new
  `test-source-graph-programs.py` for committed source graphs that are whole
  programs.
- **Removed (8):** `ParametricBodyCoverage.pw` (intermediate state of one
  increment), `LoopTransferAuthorityMain.pw`,
  `RequirementPlanMissingEquationMain.pw`, `test-failure-domains.py`,
  `fixtures/ImplTraitInstances/BareShorthandInstance.pw` (duplicates; the gated
  control is named in the table), `StructuralSignatureMemoMain.pw`,
  `NominalAdmissionFailure.out` (contract gone), and
  `fixtures/RequiredTraitDelimiters/` (parked RED inputs of met-ksi4, now
  quoted in that issue).
- **Stale expectations brought back:** about thirty-five harnesses and eight scripts;
  each row of the table names the commit that changed the rule. Two scenarios
  changed shape: `RetainedAssociatedReader` lost `clone` (com-zzf3 removed the
  contract that a registered copy replays) and got `wrongProof` rebuilt on the
  real conformance through the `associated-row-proof-probe` adapter.
- **Recurrence:** `tests/tooling/test-registration.py` and its controls run
  first in the gate; `tests/tooling/test-internal-harness-gate.py` holds the
  controls of the runner and of the count in `test.sh`.

### Failures the gate now shows

| Gate entry | Cause | Owner |
|---|---|---|
| `registration(... test-distribution.py)` | no profile builds the distribution; the build itself fails | [com-0549](com-0549.md) |
| `internal/frontend/ShortProjectionBoundInstances.pw(open)` | a bound without required trait arguments ends Internal | [com-zoij](com-zoij.md) |
| `internal/frontend/RetainedSourceCallNormalizations.pw` (5 cases) | "signature recipe re-entered an active equation" | [com-78e4](com-78e4.md) |
| `internal/frontend/PreparedMemberInference.pw` | `member_nested_constructor_context` refused since `8bec52729` | [com-kxgu](com-kxgu.md) |
| `internal/frontend/AssociatedReceiverPendingArguments.pw` | `user_collection`: "signature reader requires its declaration substitution" | com-owb3, com-58zf |
| `internal/mid/DeclarationLocalAccess.pw` | `mid_float_operand_context` cannot infer | com-s922 |
| `source-graph/ViewSourceOwners/FragmentAssociatedUse` | associated call through a republished fragment | com-4k31 |
| `program-preparation/trait_subject_cycle_extension_crossmodule/Main` | accepted part reject whose expectation is open | met-bejv |

Found beside the inventory and left to their owners: the run fixture
`function_unit_result_mapping_integrity` is stale since com-30u1 ([com-psp4](com-psp4.md));
the refusal of a forged retained row proof is Unclassified at
`src/Codegen/Mono/Call.pw` (`readRetainedConformanceClause`) while its sibling
in `Bounds.pw` is Internal, an input of com-yeua; the standard ASan gate
stalls on this branch before it reaches the new entries
([com-8g8d](com-8g8d.md)).

### Runs

- Normal profile, compiler `c0cb9fd76`: `20261214T003303-test-fb0dfa`, 85
  minutes, `internal=200`, `fail=196`. Against the last run before the gate
  (`20261213T051423-test-c8dfea`, 188) no failure disappeared and the eight
  entries of the table above are the only new ones; the run at `36ddd6736`
  (`20261213T221148-test-d03e7b`) has the same failing set. The controls
  `internal-harness-gate/*` and the registration controls pass.
- ASan profile: `./validate asan` ended `stalled` twice
  (`20261213T213653-asan-34bd41`, `20261213T233740-asan-c33138`) in the raw
  compiler preparation, before phase C. The six entries this task added to
  `tests/harness/asan-gate.sh` passed when called with the commands of the
  script and LLVM 22 on `36ddd6736`: the internal runner with `--asan`
  (`declared=1 pass=1 fail=0`), `test-compiler-callback.py --asan` and
  `--execution --asan`, `test-orc-lazy.py --asan`, `test-session-jit.py
  --asan`, `test-thinlto-object.py --sanitize-worker`. Their execution inside
  the gate is unverified until com-8g8d.

Against the completion line: every test that ran before the gate has its
earlier result (the failing set of 188 is unchanged, none disappeared); the
eight new entries are tests the gate runs for the first time, each with its
defect issue. The line first read "`./validate test` shows no new failure",
which contradicted the clause that admits a kept test with its defect issue;
it was rewritten to its intent before closure (user, 2026-12-17).

### Review

The independent review (compiler `c00f9f9c7..58f85c253`) covered the
keep/remove decisions, the changed expectations and the detection of the gate.
Its blocker (a runner that stops early was counted as success) and its
findings on the registration check (self-reference, comments, files inside
named directories, one summary entry hiding new violations), on
`ShortProjectionBoundInstances open` and on the removed `wrongProof` are
repaired in `36ddd6736`. The confirmation review (`58f85c253..f66285dd6`)
found those repaired except three remainders, repaired in `c0cb9fd76`: a
script was reached by any text that contained its file name (four pairs of
scripts share a name across directories), an import covered every file with
the same stem in any directory, and a stop in a later section of program
preparation was hidden by its known failing case. The same commit puts the
expected outputs and C sources beside the harnesses under the registration
rule and stops the run monitor from counting an internal failure twice.
A recheck of that commit found the five points repaired and two gaps in the
repair itself (a directory import covered every file below the directory; a
file beside the harnesses was matched by name in any directory), closed with
their controls in `f4b0e16e8`. That commit changes only the registration check
and its README text; the check and its controls were run directly on it, the
whole profile on `c0cb9fd76`.

Not changed, with the reason:

- The end state the reviews named for registration, input declarations and
  adapters is [com-yumg](com-yumg.md). Until then a name in a trailing comment
  or inside an unrelated string still registers a script.
- The source graph runner compares stdout and the exit code of an accepted
  program but not its stderr, because `--check` always prints the standard
  library's unreachable-code warnings; a rejected program is compared by its
  diagnostic text.
- `test-mid-return-transfer.py` is one gate entry for its fourteen cases.
- A manifest the runner cannot read is counted as its own failure and as an
  incomplete run; the checker verdict (exit 0, at least one `PASS`, no `FAIL`)
  has no control of its own.

## Completion

The inventory table (file, adding commit and task, contract, decision, reason,
gate) is stored as evidence and reviewed. Every kept test is green in the gate
at the current source or has its defect issue; every removal has its reason;
the structural check and its control are registered; the manual notes are
gone; in `./validate test` every test that ran before the gate keeps its result
(a failure of a test the gate runs for the first time is covered by its defect
issue, as for every kept test); an independent review covers the
keep/remove decisions, the expectations changed and the gate's detection.

## Closure

Resolved at compiler `f4b0e16e8` (tests), recorded through `bd0ba75a4`, meta
`6665b81d`. Scope, evidence and the disposition of every review finding are in
Result, Runs and Review above. Follow-ups: [com-lzio](com-lzio.md) (wall time
of the normal suite, next), [com-yumg](com-yumg.md) (registration end state),
[com-8g8d](com-8g8d.md) (ASan gate stall), and the defect issues in the table.
