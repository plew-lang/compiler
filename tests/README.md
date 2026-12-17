# Test layout and ownership

Run the standard profiles from the meta repository: `./validate test`, `gen`,
`deps`, and `asan`. In a standalone compiler checkout, use the scripts in
`tests/harness/` directly. Each profile has a different contract; passing one
does not imply that the others passed.

## Where tests belong

| Directory | Responsibility | Entry / discovery |
|---|---|---|
| `fixtures/run/` | Executable regression inputs and stdout goldens | normal test; ASan B/C |
| `fixtures/reject/` | Expected compiler rejection; optional diagnostic substring | normal test; ASan B |
| `fixtures/panic/` | Runtime abort and required panic text | normal test; ASan B/D |
| `fixtures/part/`, `fixtures/partreject/` | Multi-module accepted/rejected programs | normal test, `Main.pw` entries |
| `fixtures/gen/`, `fixtures/genreject/` | Macro generation accepted/rejected programs | gen profile |
| `fixtures/genast/` | Input AST generation expectations | gen profile, `compiler/codegen/test-gen-input-ast.sh` |
| `compiler/architecture/` | Implementation responsibility and structural invariants | explicit checks in normal harness |
| `compiler/codegen/` | Generated LLVM, ABI, Mid emission and trace assertions | explicit checks in normal/gen/ASan harnesses; internal harness gate |
| `compiler/frontend/` | Compiler API and focused frontend capability tests | internal harness gate and explicit normal/ASan checks; see its README |
| `compiler/mid/` | Mid verifier, access plan and declaration-time effect probes | internal harness gate; see its README |
| `compiler/run/` | Former run/panic fixtures that import compiler modules, as test functions of one program | internal harness gate (normal and ASan) |
| `tooling/` | Runner, watchdog, build/measurement and sanitizer orchestration correctness | normal harness and focused Python/shell checks |
| `sanitizer/` | Sanitizer detection control and raw ownership supplement | ASan E |
| `harness/` | Normal, generation, dependency and ASan suite orchestration | four standard entries plus the internal A/B stage |

`fixtures/` is shared input, not a claim that every fixture is a language
specification test. Classify by the assertion's responsibility, not prefixes
such as `mid_` or the tool used. A run or panic test that imports compiler
modules belongs in `compiler/run/` as a member of its program (its stdout,
exact stderr and exit declared in the internal manifest), because a fixture
would compile the whole compiler once per test. It stays a fixture only while
another check reads it as input (the ASan ownership list, return transfer, an
origin check, a diagnostics script) or while it does not compile.

The normal harness runs its independent checks as units of
`harness/normal-checks.sh`: `test.sh` lists them and runs them JOBS-wide through
xargs while the case phases and the internal gate run, then adds each unit's
failures; a unit that leaves no result fails the profile. A unit depends on no
other unit or phase, and checks that share a working directory stay in one
unit. Each phase and unit prints its wall seconds on stderr (`plewc: phase`,
`plewc: check`). `tooling/test-normal-checks.py` holds the controls of the
listing and the merge.

The normal harness uses `harness/case-phase.sh` and the common
`scripts/support/normal-case-dispatch.py` collector for all five fixture phases.
The collector checks dispatcher status and exactly one terminal result per
discovered case; missing, duplicate, foreign or malformed results fail the phase.
`tooling/test-normal-dispatch.py` is registered in the normal harness and checks
that contract through the production callers and controlled subprocess faults,
including parallel budgets, progress and cancellation. Compiler semantics and
the separately owned gen/ASan classifications retain their own tests.

`tooling/test-normal-artifacts.py` checks normal-worker scratch ownership,
publication-before-retirement, failure/interruption preservation and concurrent
run isolation. Normal phases report their artifact root under
`tmp/normal-cases/`; each case has a small adjacent JSON receipt. Only exact
semantic PASS retires its payload after IR/link/runtime/golden consumers finish
and the result is atomically published and synced. FAIL/pending payloads remain
for diagnosis; use the receipt's case/source/directory to find them. A PASS with
`retired: false` may mean interrupted/failed cleanup after result publication;
inspect directory existence and the run result rather than treating it as a test
failure or assuming all files remain. Keep unresolved/needed comparisons; apply
the development workflow's cleanup review when their purpose ends. This policy
covers common normal workers, not unrelated build/self-host/scratch artifacts.

`tooling/test-compiler-link-profile.py` is registered through the self-host tooling
gate. It checks explicit ThinLTO input kinds, selected-tool provenance, native
object noninterference and real text/LTO-object links with one runtime C. Ordinary
object files and bare bitcode cannot stand in for summary-bearing ThinLTO input.
Its small cross-TU control checks actual optimization and preserved exports; it
does not certify the compiler's fixed point or performance.

`compiler/codegen/test-buffer-capacity.py` is registered in the normal harness.
It checks the actual emitted runtime at O0/O2 with bounded allocation-failure
injection, overflow/header/zero-size limits and unchanged backing on failure,
then runs the shared Buffer fixtures through lazy execution. Its optional
`--asan` instruments this native runtime harness with ASan/UBSan; public AOT
fixtures also participate in the standard normal and ASan suites.

`compiler/codegen/test-global-modules.py` is registered in the normal harness,
which runs its default, `--requested`, `--synthetic` and `--exposed` modes from
one build of `GlobalModules.pw` (one result line per mode).
It links separate global-definition and executable modules, checks shared
storage and initialization behavior, and saves evidence under
`tmp/lazy-build/` (one directory per mode). Its `--requested` mode checks one executable body per module, cross-module calls,
and a shared global definition. `--synthetic` exercises standalone closure-body,
environment-drop and existential-witness requests; `--exposed` exercises a C
entry and its callee in separate modules. No mode proves ORC
execution or sanitizer safety.

`compiler/codegen/SessionModule.pw` is a native embedding harness of the
internal gate. Its stdout is an LLVM module, which the gate links with the
runtime and runs (`stdout_module`). It verifies main-only generation with an
invalid unused body and terminal
session failure when that body is requested. Its `raw-body-failure` scenario
verifies that an unregistered body returns an Unclassified failure and that the
next request retains the same diagnostic without a module.

`compiler/codegen/test-orc-native.py` builds and executes `OrcNative.cpp` against
the selected LLVM. `--asan` defaults to LLVM22 and checks bridge ownership with
ASan/LSan; it does not instrument the generated JIT instructions. This check is
registered in the normal harness and covers object/ORC layout admission,
shared storage, existing host symbols and terminal failures. Its deferred
callback controls observe the module and context being destroyed before the
failed process exits.
Compilation retains debug objects and supervises each compile/link stage through
the shared60-second idle monitor. The separate link avoids implicit macOS dSYM
packaging. `tooling/test-native-orc-watch.py` exercises the actual harness with
bounded tool doubles, checking progress transport, failure and signal handling;
normal and ASan modes retain the same native assertions.

Native test builds use `scripts/support/native_build.py`, an argv/logging
adapter to the existing `process_watch` supervisor. Known clang producers enable
real IR-pass progress; opt producers use their pass-manager diagnostics. Avoid
timestamped legacy machine-pass detail for ordinary fixture builds: producing
those lines can dominate compilation of large IR even when logs are compact.
Check observer cost and output equality on a representative large input.
Machine-codegen/link intervals without events remain bounded by60seconds; an
actual longer gap needs a real progress provider, not a deadline increase.
The normal suite builds the unsanitized compiler backend archive once and names its
record in `PLEW_COMPILER_BACKEND`; a script that asks for it
(`llvm_link.compiler_backend(..., shared=True)`) gets a copy when the record matches its
source root, llvm-config and clang environment, and otherwise, or run alone, builds its own.
Each stage retains the 60-second inactivity bound, selected optimization and
sanitizer settings. Use named per-stage logs or a unique trace prefix for repeated
builds. Tool queries, deliberate watchdog faults, private compiler-failure
channels and application execution deadlines retain their separate contracts.
`tooling/test-native-build-watch.py` covers the physical-signature entry and
shared native backend producer without replacing their native assertions.

`compiler/codegen/test-orc-lazy.py` checks synchronous first-call callbacks,
stable entry addresses (including self references), integer/FP/stack arguments,
new registrations during preparation, unused bodies, and terminal failure.
`--asan` checks native bridge ownership on LLVM22; JIT instructions are not
instrumented. The callback is native C++ in this check, not CompilerSession.

`compiler/codegen/test-session-jit.py` executes a main lowered by CompilerSession
through the native ORC bridge while leaving an invalid unused body unrequested.
It checks consuming module transfer on success and terminal failure. `--asan`
instruments the Plew embedding harness and native bridge, but not the nested
JIT-generated instructions. Runtime state isolation and source-call lazy stubs
remain separate product requirements.

`compiler/codegen/test-compiler-callback.py` (default and `--execution`),
`test-orc-lazy.py` and `test-session-jit.py` are registered in the normal
harness and, with `--asan`, in the ASan gate.

`compiler/codegen/test-mid-return-transfer.py` is registered in the normal
harness: it links the return-transfer run fixtures at `-O2` (the run phase
links them at O0) and checks the buffer wrapper of a returned byte array.
Its `--asan`
option does not instrument Plew LLVM load/store
accesses; use the standard ASan gate for memory-safety evidence. A filename
alone does not register a test.
Dependency tests create isolated packages in scratch; their implementation is
`harness/test-deps.sh`, not another copied fixture corpus.

`fixtures/genast/` is not automatically enumerated: adding an input also
requires registering its checks in `compiler/codegen/test-gen-input-ast.sh`.

`tooling/test-required-goldens.py` is registered in the normal harness. It checks
part/gen required-golden read failures through their production consumers and
final summaries/exits, while preserving valid empty and trailing-newline output.
Its controlled compiler/linker processes isolate I/O handling, not language rules.

`tooling/test-compiler-failure-result.py` is registered in the normal harness.
It checks the shared private record decoder, observed statuses, fresh invocation
identity, post-record signal and the actual watchdog timeout path. It does not
replace the compiler producer and normal/expose/ASan B integration controls.
`tooling/test-compiler-failure-channel.py` and
`tooling/test-failure-channel-values.py` are registered in the normal harness.
They are the producer controls of that channel, on the actual CLI and on the
Plew terminal adapter respectively.

`tooling/test-llvm-progress.py` and `tooling/test-native-object.py` are invoked
by the normal direct-object checker. The latter runs the end-to-end embedded
LLVM backend checks on the built object worker. The former checks native
quiet/progress/verbose modes, output identity and diagnostics,
output failure and retention of sanitizer instrumentation. It can also target a
standalone LLVM20/22 object worker. `tooling/LlvmProgressRepeat.cpp` is the embedding probe that
`test-llvm-progress.py` runs for repeated object requests and repeated
verbose initialization in one process.
It does not certify full sanitizer execution
or arbitrary long single-pass responsiveness. The distribution checker asserts
the same bounded native progress contract; external LLVM-tool traces remain
separate.

`tooling/test-thinlto-object.py` checks the native ThinLTO producer:
real summaries, Thin/machine link execution, error publication and borrowed-module
lifetime on the selected LLVM. The normal harness runs it with `--compiler`,
which additionally compares both
private CLI modes using real Plew code and the shared runtime C. The ASan gate
runs it with `--sanitize-worker`, which instruments the producer and
lifetime harness with ASan/LSan. This check is
separate from application sanitizer output and does not promote a compiler.

## Shared inputs and companions

Keep one input and all its companions together. A run fixture requires `.out`;
optional `.in` supplies stdin, `.c` supplies FFI support, `.ll.expect` requires a
literal in emitted LLVM, and `.out.exact` requests byte-exact stdout. Without
`.out.exact`, the normal runner ignores trailing newlines. Auxiliary `.data`
files belong beside their consumer. Panic uses `.panic`; reject may use `.err`.
Multi-module fixtures retain their local imports and support files together.

ASan B compiles the same run/reject/panic inputs with an instrumented compiler,
and `compiler/run/Tests.pw` once, which takes every test of `compiler/run/`.
C/D instrument and execute the generated run/panic programs; the tests of
`compiler/run/` are not fixtures, and the internal ASan gate builds their program
instrumented and runs each of them under ASan and LeakSanitizer. They do not replace
normal golden comparison or cover part/gen suites. A self-compiles the compiler.
E instruments the compiler before optimization and compiles the inputs listed
in `sanitizer/asan-ownership-cases.txt`, including self-compilation; the unused
nonvolatile UAF control must be detected. Keep that manifest as references to
shared inputs, never copies. Coverage must not be inferred beyond these sets.

E preparation overlaps A/B through `sanitizer/asan-schedule.py`: one CPU slot
is reserved for preparation, the remaining slots run A/B. With one slot the
stages run serially. Both must succeed before C starts with the full budget.
The two large compiler builds never overlap. The raw compiler stays private to
this invocation; E still executes every manifest input and is never skipped.

`frontend/NamedCallableValueFailureDomains.pw` checks retained named-declaration
refusals through Raw, lazy and whole owning consumers. `NamedDeclarationMain.pw`
runs inside the Frontend module for private provenance tests; it is not a
standalone public API test. The normal harness registers
`tooling/test-named-callable-value-origin.py` for CLI and alias/lazy controls.

## Internal harness gate

A harness under `compiler/{frontend,codegen,mid,run}` is a Plew program that imports
or extends the compiler source and checks an implementation contract.
`compiler/internal-harnesses.json` is the one place that states how each is
built, every invocation and its exact expected result:

- **Harness:** the file, the owning module when the harness must read private
  declarations (it is appended to a private copy of that module), and either
  its cases (arguments, expected stdout, stderr and exit status) or the checker
  script that owns the cases of a probe whose inputs it generates.
- **Programs:** the combined test programs. A harness that is a member of
  one is a test function `test<Stem>()` instead of a `main`; the program's
  file holds the one `main`, which calls the function its first argument
  names. The runner builds the program once and starts it once per declared
  invocation, so each member keeps its own process, streams, exit status and
  result line, and a panic ends only that run. Members of a program without
  an owner are modules under its directory; members of a program with an
  owner are appended, with the program file last, to one private copy of
  that module; they share its top-level names, so a declaration several of
  them need (an `extern(c)` function) is stated once in the program file. A
  harness with a checker, an adapter or `asan`, one that
  another check compiles as an entry of its own, and one that does not
  compile, is a program of its own. This form stands until the
  language's `test` syntax replaces it.
- **Adapters:** named test-only source edits, applied to the private copy
  before the build: an accessor appended to a module, or lines inserted next to
  one line of a body as an observation point. An adapter is declared once at
  the top level and named by the harnesses that need it; the production source
  is never edited.
- **Consumed:** a `.pw` that is not built on its own (a module a harness
  imports, the input of a checker script), with the registered consumers that
  read it.
- **Enumerated:** an input directory that a registered consumer reads whole
  (it runs every file it finds there), with those consumers.

`compiler/test-internal-harnesses.py` builds each program once and runs every
declared invocation; its docstring owns the manifest format. The normal harness
calls it: result lines are `PASS internal/<file>` and
`FAIL internal/<file>(<stage>)`, and the summary line counts `internal=N`. A
harness that does not compile or link fails; it is not skipped. The runner ends
with the number it declared, and the normal harness fails a run whose result
lines do not add up to it. The ASan gate runs the harnesses that declare
`"asan": true`. `tooling/test-internal-harness-gate.py` holds the controls of
both: the runner's result for each kind of failure, and the count for a runner
that stops early. It holds the same control for program preparation, whose
failing cases are counted one by one and whose final line the normal harness
requires. A README describes what a test controls, not how to run it.

`tooling/test-registration.py` is registered in the normal harness and enforces
the [registration rule](#adding-or-changing-a-test): every `.pw` directly under
those three directories is a declared harness or a consumed file, every file in
a directory below them is read by a registered consumer (named with its
directory by one consumer, reached by a relative import of a covered module, or
in an enumerated directory), every other file beside the harnesses (an expected
output, a C source) is named by the manifest or by a registered script that
names its directory or stands in it, and
every `test-*.py` / `test-*.sh` outside `harness/` is called from a file of
`harness/`, from a script that is, or as a declared checker. A script is named
by a path that ends at it; its bare file name counts only from its own
directory. A name in a full-line comment or a docstring registers nothing. The
check reads text; it does not execute the profiles, so a name inside another
string still counts.
Its `--self-test` controls run first on miniature trees.

## Adding or changing a test

Start with the required [TDD rules](../../agents/development-workflow.md#タスク開始時に必ず読むtdd規則).
This section owns assertion validity and registration. For each scenario, check:

- **Expectation:** derive it from spec/design, not the current compiler output.
- **Detection:** assert the intended result or rejection reason; unrelated errors
  must not make the test pass.
- **Path:** verify the actual entry/mode and decision being exercised. Local copies
  and direct global calls differ; closure creation does not test invocation.

Keep grounds in a short comment, task or canonical link.

1. Search existing inputs and assertions for the same behavior and failure
   mechanism, including internal and sanitizer checks.
2. Reuse a fixture for another independent IR/trace assertion when it already
   exercises the required path. Keep runtime verification in the normal suite
   unless the additional execution tests a distinct compiler mode or contract.
3. Add a separate input when it needs a distinct failure, ownership path,
   language construct, or compile mode. Explain that distinction in its comment;
   matching stdout alone neither proves redundancy nor justifies a new copy.
4. Place inputs with companions; place assertions under their owning category.
   No committed test is manual: register it in a standard profile in the change
   that adds it. An internal harness is registered by its entry in
   `compiler/internal-harnesses.json`; a checker script by a call from a profile
   entry (`harness/*`), from a script that is itself registered,
   or as the checker of a declared harness. Update this map if its suite
   coverage differs. A probe used only to take RED and GREEN for one
   increment stays in ignored `tmp/` and is not committed.
   `tooling/test-registration.py` fails the normal harness for a file that no
   declared gate consumes.
5. Update sanitizer E's shared-input manifest for new ownership paths as needed.
   Never substitute compiler crashes for expected rejection, skip missing
   expectations, or weaken instrumentation to make the suite green.
6. For relocation, update every consumer, relative root/import and document.
   Compare the entire input/companion set before and after; keep deletion or
   assertion changes in a separate change. Validate all affected profiles.

Build and diagnostic utilities live in `../scripts/{build,diagnostics,support}/`;
production helpers are not test assertions. Scratch and generated artifacts stay
under ignored `tmp/`, outside committed fixtures.

## Test validity and coverage review

Before task closure, reconcile scenarios with assertions, actual paths and
results under the TDD rules. Reuse existing green controls only after checking
their grounds and paths. API/removal guarantees also need structural evidence.

For corpus audits, enumerate assertions from actual harness discovery, explicit
scripts, the internal harness manifest and generated cases. Compare this
set with controls derived independently from spec/design. Classify findings as
valid, wrong expectation, weak/unintended path, reached from no profile, missing
control, unresolved semantics or separately unsupported feature. Check original intent
before changing/deleting expectations and follow existing stopping conditions.
Audit closure requires scoped evidence and owned follow-ups, not completed repairs.
