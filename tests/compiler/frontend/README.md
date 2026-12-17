# Frontend implementation regressions

These are internal tests, separate from the language fixture suite. Use the real
owning module and its imports: usually `src/Frontend`, with declaration/session
bridge probes rooted in their owning modules. Never compile an individual
`src/Codegen/...` part as a substitute: it lacks the owning `Comp` definition and
does not test the implementation in context.

Every harness in this directory is declared in
`tests/compiler/internal-harnesses.json`: how it is built, each invocation and
its exact expected stdout, stderr and exit status. The normal profile builds and
runs them through `tests/compiler/test-internal-harnesses.py`; a harness that
does not compile or link fails. Most harnesses are test functions of the
combined programs `Tests.pw` (standalone), `FrontendTests.pw` and
`CheckedProgramTests.pw` (appended to their module); a new harness joins the
program of its kind and its `main` dispatch. Checker scripts (`test-*.py`) are called from
`tests/harness/normal-checks.sh`. The [test rule](../../README.md#adding-or-changing-a-test)
owns registration.

The paragraphs below state what each test controls. A scenario name is the
argument of a declared invocation; the manifest is the complete list, and a
name is quoted here where it explains what the scenario controls. A probe
described as running inside a module reads that module's private declarations
without widening production visibility.

`TypeTermPublication.pw` checks projection publication outside Lower, receiver
argument substitution, structural inequality, and allocation-free equality.

`TemplateDependencyUnfinalized.pw` checks that a published implicit-call slot
cannot satisfy a different, unfinalized slot. The failure is a returned compiler
diagnostic, not a panic (SIGABRT): the harness receives it, reports the
diagnostic in the companion `.err`, prints the `.out` marker and exits 0.

`TypeHeadResolution.pw` directly checks `Comp.resolveTy` with lexical ParamIds,
shadowing, recursive substitutions, existential/applied heads, retained views,
contextual Self/Item, legacy zero-nameId input and out-of-range identities.
It does not establish source-wide conformance or replace the ordinary
generic/associated-type language controls.

`RawProjectionBinding.pw` loads a valid conformance, then directly invokes
`Comp.resolveAssocProjection` with an unrelated receiver and a wrong trait
instance. It checks the existing Unclassified diagnostic and an exact positive
control.

`CallableLayoutSignatures.pw` stops after declaration admission and observes
the actual layout workset. It checks both the plain parameter and projected
result from an unused generic method with a distinct implementation binder.

`CallableLayoutReceiptMain.pw` runs inside Frontend and invokes the layout
collector after dropping its saved signature or replacing the requested
parameter occurrence. It requires Internal diagnostics and a successful retry
after restoration.

`SupertraitAdmissionMain.pw` runs inside Frontend. A missing supertrait through
actual declaration loading and early callable-form matching distinguishes
Source admission from Raw input. It checks phase and active-set cleanup,
re-entry with the parent marker intact, and repeat failure without publishing a
receipt.

`SelectedRequirementPlanMain.pw` runs inside Frontend. It reads the original
selected requirement from a real analyzed call, checks the intact plan, and
removes only its normalization equations. The checker must reject the altered
plan as Internal for the missing required equation.

`TypeGroundHead.pw` directly checks `Comp.tyRefIsGround` head-only returns,
nominal canonical closedness and recursive ordinary/record/associated/view
children, plus deferred and failed projections. Its synthetic declaration
facets exercise structural queries, not executable source admission.

`OwnershipFailureDomains.pw` checks raw semantic ownership refusal/cache retention,
foreign-session/unknown-owner/out-of-range provenance, owned lazy repeated
requests and whole/eager checks. It does not authorize raw mutable verifier
state as source.

`InheritedDeclarationProgramMain.pw` runs inside DeclarationProgram and checks
actual declaration Mid preparation. `InheritedCheckedProgramMain.pw` runs inside
CheckedProgram and collects whole-check/executable-preparation outcomes,
including inherited arguments, closures, provided methods and unused
parameters. These stages do not execute emitted code. The separate
`test-inherited-projection-admission.py` checks check, AOT and ORC on the CLI
and links and runs every accepted AOT output. Fixtures and expected refusals remain strict even while a task is open.
`ExpectedResultBoundaryMain.pw` runs the real Direct contextual-result proposal
inside Frontend. It checks rigid caller-owned replacements, unknown binder
completion, known-slot preservation and mismatched-result refusal.
`RecursiveExpectedResultMain.pw` runs whole Source checking inside
CheckedProgram, comparing an inferred closure with an explicitly typed control;
it does not instantiate an unbounded recursive call. Neither replaces CLI
execution gates.

`FreeCallVisibilityFailureDomains.pw` checks the three ordinary free-call
visibility failures, private retained evidence, raw/retry/drain preservation,
shared ownership observation and eager/session interpretation. It covers
Function/Global/Closure owners, expression0, unused lazy bodies, forged
kind/location/session/owner/arguments, changed/synthetic operations and
same-text ordinary reports.

`NonCallableBindingFailureDomains.pw` checks the actual selected-value refusal,
raw/cache/drain retention, owning lazy/whole/eager interpretation, and rejection
of foreign or mismatched owner, target, type and argument provenance.

`LexicalCallBindingFacts.pw` checks inferred, annotated and imported-alias global
callee identity in source templates, together with original pending type-cycle
and implementation-limit failures. It does not claim global callable execution;
that final consumer is tracked by `com-za4f`.

`GlobalCallableSnapshotOrigin.pw` checks the canonical callee snapshot's actual
global source and receiver identity, including same-type swaps, a forged origin,
overwrite and inout mutations, with a valid read control.

`GlobalCallableDependencyOrder.pw` checks single-global and two-global callable
storage-read cycles, source-owner failure and repeated failure without publishing
an initializer plan. It does not certify transitive callee effects or the general
startup dependency graph (`com-fkxl`).

`FreeCallCacheOutcomes.pw` checks that a nonstatic marker and an out-of-range
selected cache row cannot publish a source refusal. The existing ordinary
`CalleeCacheDeclarationGrowth` fixture separately preserves the observational
no-static answer across declaration growth.

`test-lexical-call-access.py` checks argument access recording for a
function-value call. The driver creates isolated source copies with a private
observation shim and requires its deliberately omitted recording control to
fail. It exports no product test API and does not establish complete
function-value argument admission (`com-l4x2`).

## LLVM-independent program preparation

`PreparationTests.pw` is one test program of four members, `PreparedProgram.pw`,
`FrontendInputs.pw`, `DiagnosticValues.pw` and `StringLiteralValues.pw`; its
first argument names the test to run and the test's own arguments follow.
`test-program-preparation.py` builds it once at `-O0`, links it with only its C
runtime, asserts that no LLVM dylib is needed, and starts it once per check.

`PreparedProgram.pw` invokes the production frontend and shared preparation,
without importing Backend. The script compares successful CoW/async/closure
preparation and borrow/receiver/global conflict diagnostics with the selected
compiler. It does not execute the checked application's main or claim
whole-target checking of unused bodies.

`FrontendInputs.pw` exercises explicit in-memory input with two independent
Comp instances, source names, and options. The script passes a nonexistent
source argument and invalid stdin, and compares with FrontendInputs.out:
analysis must use only the supplied requests.

`DiagnosticValues.pw` renders two structured diagnostics, checks their exact
stderr format, and continues to normal exit. This verifies rendering, not
propagation from all existing frontend failures. `StringLiteralValues.pw`
checks that literal decoding reports semantic failures without terminating its
caller.

The returning-failure mode calls analyzeFrontend directly and then prepares Mid.
It verifies the same diagnostic as the terminal CLI for borrow conflicts, missing
returns, move receivers, deinit constraints, syntax/part rules, unique containment,
trait ownership, existential formation, import visibility/cycles, public API
closure, derive visibility, and parameter ownership modes. The gen failure mode
sets the production gen option while preserving the same returning boundary. FrontendInputs also verifies that
a missing source returns an error before independent valid requests succeed.
This covers migrated boundaries; other frontend checks still terminate.

`DestructionShape.pw` checks declaration-only destruction selection on
`DestructionShapeInput.pw` with the standard library, and on the compiler
source (`src/Compiler.pw`). It compares every
available finalized contract with its declaration shape, verifies a destructor
is discoverable, and asserts that shape queries add no executable body,
final destruction contract, or record layout. Open TypeTerms and declaration
heads with incomplete generic arguments are not passed to this closed-instance
API; their dependencies remain separate analysis obligations. Every available
final contract must pass those eligibility checks and is compared; filtering
cannot silently omit a published contract.

`FailureDomains.pw` checks typed diagnostic values with identical rendered
messages, `ProducerFailureDomains.pw` actual source/input producers, repeated
failed owner requests, queue draining and stage conversion, and
`MidFailureDomains.pw` stage-specific returned causes, absent Mid coordinates,
and retained producer diagnostics. They do not certify the private
process-result channel, normal/expose/ASan rejection consumers or the whole
failure-classification migration. Those integration gates remain required.

`TraitCycleInputAdmission.pw` is the met-c1pg raw graph-input regression.
Scenarios `missingOwner`, `invalidRef`, `unknownNominal`, `foreignOwner`,
`invalidRange` and `traitArity` assert the respective exact Input refusals. Its
Input-domain and exact input-failure assertions distinguish malformed requests
from actual source cycle refusals. These cases do not certify the task's
complete binder, identity, source-set or ordinary-source contract.

`TraitCyclePatternInputs.pw` covers graph-input binder membership versus matching
eligibility, duplicate binders, nominal/primitive/function arity, name identities
and record-projection children: scenarios `viewedBinder`,
`foreignBinder`, `duplicateBinder`, `nominalArity`, `nameIdentity`,
`binderNameIdentity`, `primitiveArity`, `functionArity`,
`recordProjectionInvalidChild`, `recordProjectionValid`,
`rawMissingProjectionMember`, `rawMissingMemberWithSourceSite` and
`rawMissingMemberWithUseList`. The last three assert Input-domain rejection
even with an authored coordinate or a forged public use-list entry.
`parameterArity` rejects an applied lexical parameter and `cyclicTypeTerm`
rejects a recursive raw term; `viewedBinder` remains a valid contrast.
View admission scenarios are `invalidViewOwner`, `viewOwnerNameMismatch`,
`unknownExtension`, `multipleTraitViews` and `duplicateTraitView`: exact Input
refusals for malformed selectors, normalization for a repeated valid trait.

`TraitCycleCanonicalIdentity.pw` checks with `legacy`, `same`, `distinct`,
`recordSame`, `recordLabelDistinct` and `recordChildDistinct`
that legacy/resolved carriers of one owner close the same cycle, while different
actual owners do not. Record cases ignore ABI layout names while retaining
field labels and field types. Additional scenarios `viewSame`, `viewDistinct`,
`extensionLegacy`, `extensionSet`, `extensionDistinct`, `projectionMirror` and
`viewSameSpellingDistinct` check resolved owner identity, legacy carriers,
unordered/deduplicated extension sets and receiver-owned projection views.
`viewSameSpellingDistinct` loads the two actual same-named trait owners under
`fixtures/TraitCycleViews/`.
The `projectionDistinctInstances` and `projectionSameInstance` scenarios use
symbolic projection terms as graph inputs and verify that different positional
arguments keep the edges disjoint while equal arguments close the cycle.
The ordinary source fixture supplies actual conformances to form those projections.
`TraitCycleSourceInputs.pw` checks with `unknownNominal`,
`primitiveArity` and `missingProjectionMember` the exact Source
diagnostic for each authored error (the default scenario is `unknownNominal`).
These bounded checks do not certify the whole task, source-set semantics or
final gates.

`SemanticTraitViewTerms.pw` is a com-zdod regression. Its scenarios include
`differentArguments`, `useProvenance`, `children`, `closedness`,
`projectionPresence`, `topLevelView`, `closedControl`, `environment`,
`nestedEnvironment`, `callerOwned`, `witness`, `legacyGrounding`,
`projectionNormalization`, `rigidViewMismatch`, `alphaViewMismatch`,
`completeViewSet`, `genericBinding`, `genericBindingControl`, `occursView`,
`duplicateBuilder`, `nominalBinderCollision`, `qualifiedAlphaDifferent`,
`qualifiedAlphaOwnerDistinct`, `qualifiedAlphaSame`, `rigidParamScope`
and `rigidParamScopeControl`.
It tests production semantic view storage/readers, not source syntax or final
method dispatch (which have separate follow-up tasks).

The com-zdod raw-input increment adds TraitCyclePatternInputs scenarios
`viewArity`, `viewExtraArity`, `viewArgumentRef`, `extensionArguments`, `viewArgumentBinder`,
`differentViewInstances`, `viewMetadataAfterNormalization`, and TraitCycleCanonicalIdentity scenarios
`viewArgumentSame`, `viewArgumentDistinct`, `viewArgumentDuplicate`,
`viewNestedDuplicate`. An assertion abort is a failed test, never a pass.

`SemanticTraitViewConsumers.pw` is a com-zdod regression for production
compatibility, argument recovery and recursive view-cycle consumers. Its
scenarios include `compatibility`, `compatibilityControl`,
`compatibilityMirrorControl`, `argumentStored`, `argumentExplicit`,
`argumentControl`, `argumentDuplicateControl`, `genericCycleViewArgument`,
`genericCycleControl`, `traitSourceActivation` and `bodyInstanceKeys`. The
source setup deliberately declares a trait and an
extension with the same spelling to check that resolved source kind controls
activation. It does not certify source parsing of parameterized view syntax.


### Canonical extension identities

`ExtensionFinalIdentity.pw`, `LegacyExtensionIdentity.pw` and
`ExtensionIdentityBindings.pw` exercise the compatibility final resolver,
materialized AST conformance registration and sealed module-binding identity
respectively. Legacy identity also has the scenarios `spanless`, `trait`,
`spanlessTrait`, `unknown`, `spanlessUnknown`, `foreign`, `spanlessForeign`,
`method`, `spanlessMethod`, `foreignMethod` and `spanlessForeignMethod`. The
foreign setup deliberately chooses the same-spelled
bundle whose module differs from the interner's first name occurrence; method
cases check both registered Func/Conform identities and original defOffsets.
The first covers value and associated resolver APIs; it does not cover
parser-to-associated-call dispatch.

`ViewSourceOwnerAdmission.pw` checks actual file graph admission for
`TraitOnly`, `ExtensionOnly`, `DistinctSourceKinds` and
`DistinctExtensionOwners`. The harness asserts admission;
`test-source-graph-programs.py` runs the same files on the CLI, where they
select the bodies `11`, `22`, `11/22` and `22/33`.
`FragmentAliasUse.pw` adds two fragments and two alias/republication paths and
prints `41/42`. The related associated-call input
`FragmentAssociatedUse.pw` is declared with the same intended output and fails
until com-4k31 is repaired. The existing
normal `extension_assoc_source_select.pw` provides the smaller same-module
associated-call control. See the task evidence for candidates and exact results.


### Collision diagnostic context

`ModuleBindingCollisionLocations.pw` has the scenarios `TypeTrait` (default),
`DifferentImportedKinds` and `ImportedTypeLocalTrait`. Its stderr carries the
primary error and the `previous binding is here` note at the two original
fixture lines. It also inspects the returning service's
Source failure and structured note locations. Registration order, rather than
source line order, determines which conflicting binding is primary.
`DiagnosticNotes.pw` is a leaf test of notes with unpositioned primaries,
line/file/unpositioned context and warning/failure-domain independence; its
stderr is compared exactly.


`ConformanceOnlyExtensionOwners.pw` is another identity control. The File graph
under `ViewSourceOwners/ConformanceOnly` uses two same-spelled, differently owned
bundles with no methods. It checks Conform IDs/source modules, individual and
composed view sources, and the actual proof-source activation query's exclusion
of the other bundle. It does not certify complete trait-instance proof search
or associated-call dispatch. `test-source-graph-programs.py` checks and runs
the setup as a program without output.

### Value source-application consumers

`ValueViewApplicationConsumers.pw` covers direct Syntax and the materialized
ExprAst adapter: the default scenario and `nested`, `multiple`, `missing`,
`extra`, `named`, `indexOnly`, each also through the adapter (`adapter`,
`adapterNested`, `adapterMultiple`, `adapterMissing`, `adapterExtra`,
`adapterNamed`, `adapterIndexOnly`). Success inspects exact owner,
arguments/children and original source-name range. Refusals require the selected
branch's diagnostic at its original line, Unclassified because this caller-owned
analysis has no source authority; the materialized invalid type
receipt also retains its exact offset. Adapter setup must succeed before Lower
is exercised. A comment carries the source text for an explicit programmatic
AST without forcing the setup analysis to consume that expression. These are
formation/handoff controls, not full conformance proof or final method dispatch.
`SourceViewApplications` and `ArrayViewAdmission` preserve existing value/plain
and extension/zero-arity/parenthesized indexing paths separately.

`QualifiedValueViewApplications.pw` covers the direct import (default) and
`ValueBarrel`, `ValueAlias`, `ValueQualified`, `ValueQualifiedAlias`, each
directly and through `adapter`. Actual File
graphs contain I64 and Bool instances of one imported trait; the test checks
canonical owner, each argument and exact original source-token range through
direct Syntax and materialized Lower. CLI fixtures call both target bodies
from main. This covers selector formation, not final method dispatch.

`ModuleBindingPublicationControls.pw` has the scenarios `MixedAlias` (default),
`MixedReexport`, `MixedNamespace`, `MixedAliasPrivate`,
`MixedReexportPrivate`, `MixedNamespacePrivate`, `SameNamespacePaths`,
`LocalImportedOverloads`, `ExternFunctionValueCollision`,
`ExternTypeTraitCollision` and `ExternSeparateNames`. They preserve individual
overload publication and defining-module authority, namespace identity dedup,
local/imported overload unions and unused extern-name collision admission.
The harness asserts publication; `test-source-graph-programs.py` runs the
inputs on the CLI: the three published
routes and the same namespace print 11/22, the local/imported union prints
11/33, and rejected inputs exit 1 with the intended
Source diagnostic. Source rejection followed by the existing
ORC diagnostic wrapper is not certification of that failure-transport boundary.

### Qualified type paths

`QualifiedTypeViewConsumers.pw` has a default scenario and
`QualifiedTypeReexport`. It inspects qualified complete/zero-arity views and
associated projection storage, canonical owner and original source coordinates.
`QualifiedTypePathEdges.pw` has a default scenario and `precedingExtension`,
`precedingTrait`, `missing`, `extra`, `named`, `suffixArguments`, `multipleSuffix`,
`extensionProjection`, `afterProjection`, `namespaceArguments`. These inspect
receiver/projection separation and require the intended refusal on invalid
paths, Unclassified because the analysis is caller-owned.

`MaterializedTypePathControls.pw` has a default scenario and `legacy`,
`foreign`, `empty`, `shorthand`, `nominal`, `any`. It covers materialized rich
Lower, legacy projection with preceding rich extension, spanless lexical type
site authority, malformed-input refusal and non-interference. `shorthand` proves
only existing admission/name/ParamId receiver retention. `shorthandInstance`
requires the shorthand projection's complete bound instance (trait owner and
argument), the retention com-amjl states.

## Authored type provenance prefix

`AuthoredTypeUseProvenance.pw` covers original occurrences/ParamIds, eight
lower entry wrappers across both adapters, nested/error scope restoration and
raw interning.
`Lowered` is a provenance-store state, not successful source/proof admission;
common source-admission REDs and final-consumer tests remain required by com-amjl.

`AuthoredTypeUseRoles.pw` is an assertion companion to provenance.
It verifies occurrence demand categories and nested/failure restoration, with
exact signature/default/body sites for free functions and methods in both AST
adapters. It does not certify admission, all delayed owners or consumers.

`AuthoredTraitQueryEnvironment.pw` runs inside Frontend, with a default scenario
and `conditional`, `matching`, `concrete`, `projected`, `projectedNoPremise`,
`conversion`, `callBoundary`, `boxingBoundary`, and `globalBoundary`. It checks that an unrelated
body cursor/substitution cannot change an explicitly scoped conformance query,
associated predicates use type equality rather than value conversion, and
valid generic calls/boxing retain their declaration premises at admission.
It does not certify source-view admission, all interface replay paths or
query-free interpretation of every frozen proof.

### Authored free-signature view admission

`AuthoredSignatureAdmission.pw` checks declaration occurrence receipts, exact
free-function signature slots, source trait-view admission and interpretation of
retained root proofs. Its scenarios are the default and
`unrelated`, `wrong`, `foreign`, `declaration`, `standaloneMissing`,
`standaloneDirect`, `direct`, `resultMissing`, `nestedMissing`, `nested`,
`concrete`, `slots`, `valueSlots`, `roles`, `inherited`, `extension`, `store`,
`standaloneReader`, `receiverTrait`. The standalone reader controls cover
absent callable constraints, a nonconforming substituted receiver, a mismatched
retained proof, and a valid prepared environment.

This harness does not certify nested
projection consumption, other declaration owners, or the distinction between a
known Unit associated output and missing output. Public companion fixtures
`trait_view_admitted_signature`, `trait_view_unbounded_signature` and
`trait_view_wrong_instance_signature` are discovered by the normal suite.

`AuthoredNestedSignature.pw` checks recursive reading of retained free-signature
recipes. Its scenarios include the default and `array`, `record`, `function`,
`siblings`, `short`, `missing`, `once`, `result`, `receiverView`,
`missingReceiverView`, `selectorArgument`, `receiverArgument`, and `proofBinders`.
These cover nested
projection outputs, exact result slots, independent receiver-view evidence,
missing evidence and one-step caller/proof-binder substitutions. They do not
establish absence of fresh queries deeper in shared proof replay, production
consumer migration, or complete associated-output substitution coverage.

`AuthoredProjectionBoundOrigin.pw` checks that one original where argument
remains Declaration-owned and its recipe is shared by repeated
parameter/result/body short projections, in the default scenario and with
`value`, `default`, and `valueDefault`. `ProjectionBoundContextControls.pw`
checks later-clause dependencies, nonmember prefiltering, failed-context
restoration, and legacy synthesized subjects (`later`, `nonmember`,
`recovery`, and `legacy`).
The `whereSyntax` and `whereValue` scenarios check ordinary where-clause diagnostics,
frame restoration, and canonical trait owner publication.
The `requirementWhereSyntax` and `requirementWhereValue` scenarios check the same
boundary for raw trait requirements, including no partial trait publication.
The `requirementSignatureValue` scenario checks the exact inherited trait
instance and distinct authored slots, then rejects a different instance.

`ImplProjectionBoundOrigin.pw` checks that two methods reuse a single
impl-owned bound argument in signature, body and default projections. Its
scenarios are `syntax`, `value`, `syntax shadow`, `value shadow`, `syntax later`,
`value later`, `value qualified`, `value recovery`, `value receiverRecovery`
and `value signatureAdmission`. The controls cover same-spelled binders,
later clauses, nonmember filtering, failed frame restoration and the value
adapter's legacy name-only rows. Receiver recovery checks that a rejected
impl cannot authorize its already registered member's implicit receiver premise.
Signature admission checks the sealed boundary: an impl the value adapter lowers
after the declaration sweep gains no signature receipt, with the declared trait
instance or a different one, and reading it is an Internal refusal.

`RetainedMethodSignatureConsumers.pw` reads
`tests/fixtures/run/retained_method_signature.pw`. It compares the selected
call and body signature
against the admitted nested projection, checks the inout receiver, and
requires both consumers to reject a body environment with missing impl evidence.
On `tests/fixtures/run/self_projected_iterable_runtime.pw` the `provided`
scenario checks the selected placement and
rejects missing receiver evidence or a foreign lexical Self.
The `receiverReplay` scenario checks receiver equation replay on
`tests/fixtures/run/provided_signature_concrete_receiver_projection.pw` and
`tests/fixtures/run/provided_signature_nested_receiver_projection.pw`.

`AuthoredRecipeIntegrity.pw` checks the admitted constructor graph against the
canonical child visitor. It runs inside Frontend: the declaration
sweep seals signature admission, so the harness reopens the private admission
phase to pass its forged owner to the sweep's validator. Its scenarios are
`valid`, `shape`, `term`, `label`, `forged`, `foreign`, `representation`,
`validRepresentation`, `representationSource`, `derived`, `receiver`,
`representationPosition`, `memoPosition`, and `nestedReceiver`. Invalid
metadata must be rejected in the Internal domain with the rule's own message
and a valid recipe must gain its receipt.

The current free-signature increments do not certify other declaration
owners or whole-task completion. Scope and reproducible evidence are linked
from `docs/issues/com-amjl.md`.

### Prepared callable clause snapshots

`RetainedConstraintSnapshots.pw` checks the shared Function/Requirement clause
reader's immutable bound and publication environment. Its scenarios are the
default and `foreignArgument`, `foreignReceiver`, `foreignProof`, `missing`,
`foreignFunction`, `foreignClause`, `duplicate`, `empty`, `unresolvedArgument`,
`unresolvedPredicate`, `wrongArgument`, `wrongPredicate`, `identity`,
`wrongSubject`, and `predicate`. The raw unresolved snapshots must remain
Deferred even when existing
conformance could normalize them; they are internal integrity controls, not
successful source-admission examples. Valid replay preserves the same proof;
instance equality includes the saved full obligation and its original context.

Raw Arena issuance remains a trusted internal construction boundary. These
controls do not certify sealed issuance, all proof variants, deeper witness
normalization replay, or production source-signature consumer migration.


`RetainedConformanceClauses.pw` checks one retained conditional-conformance
clause using the selected witness's own binders and saved normalization equations.
Its scenarios are the default and `missingNormalization`, `wrongProof`,
`wrongSubject`, `missingPlan`, `noCallerMap`, `foreignMap`, `wrongSubstitution`,
and `cycle`. Missing equations
cannot become Ready. Malformed evidence must return Err. Every case checks
admission-stack restoration and a subsequent valid read preserving the same
child proof. The no/foreign caller-map cases prevent source-bound re-grounding
from becoming an alternative authority.

This reader consumes an already admitted root. It validates the requested child
and shares clause interpretation with whole-plan admission; it does not reseal
raw plan publication or revalidate every unrelated sibling on every read.
Associated/Receiver replay, deeper predicate query removal and final consumer
migration remain separate required work in com-amjl.


`RetainedPredicateNormalizations.pw` checks selected associated outputs whose
normalization is needed only on the actual side. Its scenarios include the
default and `retained`, `missing`, `view`, `nested`, `nestedMissing`, `viewPlan`,
`viewPlanMissing`, `symbolic`, `wrongProof`, `wrongReceiver`, `wrongArguments`,
`wrongOutput`, and `cycle`.
Missing/malformed actual-output evidence is rejected by both whole-plan and
clause admission. Normal recovery preserves the child proof and restores the
admission stack. `view` is a semantic visitor control; `viewPlan` additionally
covers an actual view-containing binding through producer publication and
both consumers. The raw reachable cycle check is distinct from plan admission.

`RetainedPredicateAcquisition.pw` has a default scenario and `mixed`.
The proof is `Pair[A,Two]: Dual` under `A: Parser`: its selected First stays
the projection `A#Parser.Output` and its selected Second is `I64`. Predicates
equal to the selected outputs acquire no equations. With `mixed`, Second is
stated as its raw binding projection, so only that equation may be acquired;
the already equal First projection is unaffected. This
controls structural non-interference, not a demonstrated user-program output
failure.

`RetainedSourceCallNormalizations.pw` reads a run fixture and applies one
scenario to its prepared calls:
`tests/fixtures/run/retained_associated_interface_condition.pw` with the
default scenario, `missing`, `wrongOutput`, `wrongProof` and
`missingSelectedProof`, and
`tests/fixtures/run/retained_source_call_predicate_normalization.pw` with the
default scenario, `predicateMissing`, `wrongOutput`, `wrongProof` and
`missingSelectedProof`. Every prepared call that retains
equations admits its intact plan. A plan that lost its equations is refused
with `selected call is missing a required projection equation` when the saved
equations are stated as required; for a call written in the input file the
bound comparison alone refuses it. An altered equation output, an altered
equation proof and a missing selected proof are refused for every call.

The existing `AuthoredNestedSignature` once/proofBinders cases and the internal
`associated_condition_normalization_chain` fixture separately cover once-only
substitution and multiple saved equations. These tests do not adopt chained
projection surface syntax or certify the remaining proof consumers.

`RetainedProjectionPrerequisites.pw` checks saved-equation interpretation under an
explicit caller environment. The equation first passes its own original-binder
admission with the exact Function clause; this is an internal handoff control,
not a production producer/admission test for its entire parent witness plan.
The prepared context succeeds with the same retained prerequisite and output;
`missing` rejects rather than selecting a new globally available conformance.
Both cases recover through the valid context and leave the admission stack empty.
Associated row transport, Receiver migration and whole-task gates remain separate.

`RetainedAssociatedClauses.pw` checks the conformance producer's saved complete
pre-normalization bound, exact original clause/proof, and retained equations,
in the default scenario and `generic`, `nested`, `actual`, and `actualMissing`.
The latter
two isolate projections appearing only in the selected child's actual output;
the pure boundary must reject equation removal and recover with the saved row.
Generic equations retain the impl's original ParamId. Closed clauses avoid
unrelated equations; the compatibility proof API and empty/absent publication
remain distinct. This representation increment preserves SourceAdmission inputs
and does not certify migration of the associated consumer to saved-only replay.

`PublicSurfaceFailureDomains.pw` checks that raw
analysis and repeated public rechecks stay Unclassified, fresh lazy/eager
admission classifies its own hidden-surface exposure as Source, and a public
type succeeds. This is not full-suite
coverage or authority to reclassify inference failures.

`MissingFieldFailureDomains.pw` checks raw
semantic cause/cache/retry/drain retention, receiver-owner and exact-operation
matching, foreign/unknown owners and forged operation rejection, owned lazy
retries, whole check and eager admission. It does not classify construction or
record-pattern failures. The run fixture
`DiagnosticMissingFieldLifetime` covers owned cause/location lifetime;
`field_unit_payload` preserves successful generic and record Unit-field reads.

`test-closure-capture-limits.py` is registered in normal and ASan B. Its
`fixtures/ClosureCaptureLimits/` inputs assert current implementation limits,
not forbidden source shapes. Six former reject fixtures remain covered, with
precise Limit/status/reason checks, deferred substitution cases and unrequested
lazy successes. The profile never widens the Source-only reject lane. Unique
capture source restrictions stay in `tests/fixtures/reject/`; future shape
support, including nested closures, belongs to com-b1ro.

`UniqueCaptureFailureDomains.pw` checks unique-capture refusal provenance through
raw repeated requests/drain and owned lazy/whole/eager requests. It covers
struct/enum/generic, mutable bindings and borrowed parameters, retaining unused
lazy success. Foreign sessions, failure indices, closure expressions and binding
targets cannot reuse a retained failure; equal-text Internal reports remain
Internal.

`NestedClosureLimitDomains.pw` checks the recorded nested-closure capability
failure through raw retry/drain and owning lazy/whole/eager requests. It also
reaches the direct executable-scan fallback and requires Limit there. The unused
lazy body stays unrequested.

`EmptyArrayCandidateContexts.pw` reads a real File with Std, repeats scalar/Array candidate comparisons for direct, block and branching operands, requires no expression-type or callee-cache publication, then checks the committed source call identities. The ordinary `empty_array_overload_context` fixture separately checks AOT/JIT execution.

`MemberCandidateIdentities.pw` loads real provided declarations/instances, then registers implementation-only aliases to exercise duplicate collection through bare, view-set and single-source lookups. Two copies remain one candidate; a third different declaration or proof instance must remain ambiguous. Raw alias lookups must not gain Source authority. This is not source-language alias syntax.

`NumericCandidateContexts.pw` compares real File/Std integer-wrapper candidates without publishing operand types or a callee, then checks repeated ambiguity refusals and typed/local/mixed-branch context preservation. Its run fixture separately verifies evaluation order and final execution.

`ProvisionalCallAuthority.pw` requires a real selector-only mismatch to preserve its diagnostic while leaving no selected-callee cache, including failed retries. Successful numeric, Array and typed-closure generic calls separately retain Selected entries.

`test-array-context-failure-domain.py` runs in its check, AOT and ORC modes. It
checks producer-owned failure-channel classification for real empty-array/non-array
refusals, with three valid Array context controls. It uses generated inputs in
its output directory and fails on off-target diagnostics as well as wrong
domains. It does not replace native Raw/event-mutation/cache/lifetime boundary
controls.

`ArrayContextFailureDomains.pw` checks the low-level Unclassified/owned Source
boundary, active-owner Raw recursion, retained request/cache/retry/drain, cause
mutations/foreign sessions/plain reports, real diagnostic-only free/member/
associated/extension frontiers, and exact Index/Factory operand provenance.
Index read mutations are distinct from detached IndexSet writeback. The ASan
profile also runs it (`"asan": true`), for failure-event lifetimes.

`PhaseTrace.pw` preserves the phase-monitor protocol: trace disabled/enabled,
empty labels, zero/multi-digit/U64-max counters and stride hit/miss. Both
`.out` and `.err` are compared byte-for-byte. Whole-source traced/plain LLVM
and phase-event
comparisons additionally cover the private lowering/verification progress paths.

`PreparedContextualOperands.pw` tests raw and partially prepared aggregate
constraints without publishing source facts or callee authority. Its `.out`
covers nested Arrays, structural records, fixed typed mismatches, partial
closure signatures, root generic inference, view identity, and function
arity/labels with rigid caller binders. Repeated probes preserve parent and
child terms, cache and template counts.

`ProvidedCandidateProofAdmission.pw` checks that copied provided methods with a
missing conformance proof cannot enter as matching candidates, while the valid
trait-subject path remains selected for distinct nominal receivers and the
existing generic fixture prepares successfully.

`AssociatedReceiverPendingArguments.pw` compares an omitted generic receiver,
its explicit concrete instance and the declaration receiver equation. Omitted
arguments remain candidate-local context obligations; they are not a completed
zero-argument instantiation. `PreparedContextualOperands.pw` also covers raw
non-value return branches
and candidate-owned deferred projections, including rigid caller mismatches.

`BranchCandidateFrontiers.pw` is a public-ranking test of first-normal branch readiness: late/early typed closures and numeric literals, source-nonnormal branches, a unique contextual candidate, independent generic argument completion and raw nominal values. Repeated probes preserve every expression fact, selected-callee cache, closure descriptor and template count.

`test-private-frontend.py` is a normal-suite private API runner. Its default
profile tests provided source endpoints. It copies
exact compiler source and appends its test files to Frontend's own module, without rewriting or exposing any production declaration. It checks
source/implementation endpoint positions, pinned-terminal failures, distinct
generic substitutions and retained assumption/supertrait roots. The repeated
owner/edge injection is a raw position control, not evidence that a source
program with that graph was accepted. Public multi-module provided-helper
fixtures and MemberCandidateIdentities cover actual candidate lookup and final
execution separately. It requires exit 0, exact `.out`, empty native stderr and
source immutability; compiler/link stages use the shared semantic-progress
supervisor.

The endpoint gate also compares the shared signature/obligation receiver argument
vector on actual Box[I64]/Box[String] copies, for helpers and authored conformance
implementations. It covers strict/zero/symbolic receiver failure, foreign helper
proof, conflicting nonzero ParamIds, legitimate receiver-free slots and retained
argument completion versus admission. Concrete retained contradictions are
Internal; symbolic terms stay on the existing readiness path. The generic public
fixture's associated projection is asserted in a real StaticMethod.Provided
saved argument before full frontend checking. Fixture/std/dependency and support
input hashes accompany the exact source snapshot.

The `call-inference` profile runs `AssociatedLiteralSignatureChecks.pw` and
`CallTypeArgumentConstraintChecks.pw`. The former checks selected-signature
authority for associated literal arguments, including incomplete and wrong-callee
records. The latter checks canonical binder identity, transactional matching,
and deferral of non-invertible projections. `OperandRefusalChecks.pw` also
compares caller-owned and owning frontend entry points for all four operand
refusal kinds and checks that an unissued event cannot prove a source rejection.
`ImplicitCallConstraintChecks.pw` runs the implicit Add/Iterator evidence and
bodyless-call checks, including the nested receiver layout that previously
reapplied its lexical substitution during the walk.
The shared golden requires all completion markers. ASan B compiles the same
profile with the instrumented compiler; ASan C instruments and runs the
resulting harness under ASan/LSan.

The `obligation-evidence` profile exercises declaration scopes, retained
proofs, conversion publication, and source ownership inside Frontend.
`ObligationEvidenceMain.pw` calls the internal controls in `obligation/`;
the combined golden preserves each migrated test's output. The
`InterfaceFinalEvidence` run fixture continues to exercise the public
finalization and separate Mid session, sharing its program with the private
scope check. Normal validation runs the private profile, ASan B compiles it
with the instrumented compiler, and ASan C instruments and runs it.

`FreeCallAmbiguityFailureDomains.pw` and `StaticMemberAmbiguityFailureDomains.pw` check retained negative selection. They preserve ordinary free/static/associated ambiguity and add numeric free/member/extension-view controls. The assertions cover original operand locations, kind/path/line and owner/session/argument mutations, Raw versus owned adapters, synthetic origins, retries/drains and absence of successful parent result/callee publication. The malformed-cast query Report passthrough is distinct from the equal-text Internal observer control. Public rejection fixtures are discovered separately by the normal/ASan profiles.

`GenericCallConflictMain.pw` is a private-boundary probe inside Frontend. It
exercises
Raw and source-owned typed/prepared Conflict decisions, retained known bindings
and candidate role, foreign metadata, changed arguments, synthetic operations,
equal-text Internal reports, drain retention and absence of parent publication.
Whole-session consumers and
language fixtures are separate controls; this probe alone cannot close the task.

`GenericCallConflictFailureDomains.pw` checks typed, partially contextual closure
and named-factory conflicts through raw cache/drain, owned lazy repeated body
requests, whole-session failure retention and fresh eager checking.
Public language and private provenance mutation probes remain separate controls.

`CandidateReceiverRankMain.pw` checks that a bare generic receiver with
conflicting operands remains a diagnostic candidate instead of invoking strict
selected-call inference. `ArrayContextScopeMain.pw` checks independent request
identity and Regular/Diagnostic/Unavailable Array admission, including Raw and
foreign inputs, frontier bounds and recursive/return-context preservation.
Both run inside Frontend.

`OpaqueNumericFailureDomains.pw` is the whole/eager consumer regression for
opaque caller type parameters and provided Self with integer/float literals.
Its `.out` is the exact eighteen-line success golden, including Raw repeated
requests/drain and source-owned lazy retries followed by whole-session failure.
Private provenance mutation controls remain separate.

`LexicalTypeBinderBinding.pw` checks the actual function/method/nominal type
binder classification in the presence of a same-named module callable, including
module function target0. The normal run fixture
`lexical_type_binder_callable_receiver.pw` also checks bound dispatch, an outer
binder used inside a closure, local closure priority and the ordinary global call.

`MissingOperatorFailureDomains.pw` checks actual missing operator selection in
function, closure and global owners through Raw cache/drain, owned requests and
whole/eager consumers. `MissingOperatorMain.pw` runs inside Frontend and
checks Lower serial/span,
operation/operand/owner mutation, Raw/foreign requests, unknown terms/Core,
ambiguity and failure/cursor lifetime.
`tests/tooling/test-missing-operator-origin.py` is a normal-harness gate for
concrete missing selection, lazy non-demand and preserved normal dispatch.

`OpaqueBlockFailureDomains.pw` extends the same owned/Raw consumer guarantee
to integer, float and nested block results.
`tests/tooling/test-opaque-block-origin.py` is registered in the normal harness
and checks demanded and unused bodies plus valid concrete/generic value contexts.
Successful check/build may retain existing standard-library warnings.

`OpaqueNumericMain.pw` runs inside Frontend. It
checks Raw versus private requests, retained literal/expected identities, foreign
metadata, recorded synthetic copied-span nodes, serial/span/kind mutation,
Internal same-text reports, drain and both syntax Lower entry contracts.

`SourceTypingFailureDomains.pw` checks unresolved empty-array source typing
through Raw cached retry/drain, owned lazy request then whole check, fresh whole
and eager checking, nested closure failure and global initialization.
`SourceTypingMain.pw` runs inside Frontend. It checks
Raw/request/owner/session/serial/span boundaries, missing
facts, missing completion and obligation discharge before fault injection.
`tests/tooling/test-source-typing-origin.py` separately exercises the actual CLI
channel in check/AOT/ORC, unused lazy bodies and typed-array language controls;
the normal harness registers this CLI gate.


### Index requirement refusal ownership

`SourceIndexMain.pw` is a private same-module probe inside Frontend; its
internal authority constructors stay unexposed. It distinguishes
actual read/write Lower receipts from public synthetic builders and checks
request/event/owner/serial consistency, including an optional failed-call owner.
`SourceIndexFailureDomains.pw` and its golden exercise raw versus owned failure,
retry/drain, whole/eager requests, closure and global lifetime. The copied
`fixtures/IndexRefusals` inputs are runtime File reads and must be included in
input fingerprints. CLI acceptance and non-interference are also covered by
`test-index-requirement-origin.py` and `test-dynamic-protocol-requirement.py`.

`NamespaceDeclarationMain.pw` runs inside Frontend to exercise private Lower Field / lexical namespace normalization receipts. It checks original versus synthetic/replaced expressions, request and owner boundaries, qualification identity/module/kind, and failed-builder retention. `NamespaceCallableValueFailureDomains.pw` exercises the public Raw, owned lazy, whole and eager consumer paths for function/closure/global owners, retry and diagnostic drain. Both use `fixtures/NamespaceDeclaration/`.

`TypeVisibility*Main.pw` are private same-module probes, each built separately
inside Frontend. They cover Lower occurrence provenance, declaration
and body slots, actual implementation receiver binding, retained normalization,
failure caches and exact owning consumers; `InventoryMain` also reconciles the
actual declaration occurrences with registered roots. They do not replace the
public missing-import CLI
controls or certify task completion by themselves.

`test-discovery-membership.py` executes real
check/AOT/ORC controls for shared membership admission over the single-cause
source graphs under `fixtures/DiscoveryMembership/`. It preserves the private
failure channel and source fingerprints,
and verifies legal root reuse and multiple-annotation aggregation as well as
conflict rejection.
`DiscoveryMembershipMain.pw` runs inside the actual
Frontend module; it checks raw core refusals, source authority, both diagnostic
origins and generation suppression. `DiscoveryMembershipFailureDomains.pw` is
a standalone service probe for retained failed-session diagnostics. Both read
the same graphs.

`test-declaration-labels.py` compares local
and unused imported nominal declarations in check/AOT/ORC. It requires Source
rejection for duplicate struct fields, variant names and payload labels, and
keeps legal names in separate variants/types and generic declarations accepted.
`DeclarationLabels.pw` exercises the dependency-light name comparison core,
including malformed ranges.
These focused controls do not certify the whole compiler or declaration-owner
authentication, which additionally needs private/native admission controls.

`test-parameter-group-admission.py` is a declaration-admission matrix (114 cases): named/requirement binding-name uniqueness in local/imported declarations under check/AOT/ORC, including suppressed labels and legal explicit shadowing. It requires the binding-name diagnostic and Source failure domain; closure and function-type admission have separate owners.

`ParameterGroupAdmissionMain.pw` is a private-root probe inside Frontend: equal-byte/zero-nameId comparison, distinct suppressed names, malformed ranges/spans, Raw registration/verifier/public Syntax decoding, Source/previous locations, and failed Func/trait publication. `ParameterGroupFailureDomains.pw` tests retained refusals across repeated session-open attempts.

`test-closure-parameter-admission.py` is a
96-case check/AOT/ORC matrix for closure group admission, contextual and
shadowing positives, local/imported bodies, globals/defaults/provided/generic
owner paths. `ClosureParameterAdmissionMain.pw` is a private-root probe inside
Frontend
for pre-publication checks, malformed input, cache/Raw/forged/foreign identity,
actual cross-owner transplantation and failed-builder proof retention.
`ClosureParameterFailureDomains.pw` checks Raw preparation/drain and owned
service retries, whole and eager checks with exact previous-location notes.

`MissingRequirementRootMain.pw` runs the static requirement argument matcher
inside the owning Frontend module. Its source contains a concrete Parent
conformance with an associated output and lacks the Child conformance that
the admitted projection selected. The matcher must refuse both the
otherwise matching call and the independent wrong-argument control, and
publish neither provisional substitutions nor clause proofs, even when the
Child supertrait declaration fixes the projected output. The language-level
fixture suite remains separate.

`ResultOnlyRequirementRootMain.pw` checks private result observation after
plain arguments have established the method type argument without producing
projection proofs. The Parent-only input cannot publish a type. The input
that also satisfies the admitted Child produces U32. Both forms also run with
an explicit output equation on the selected inheritance edge.

`fixtures/ProjectionMembers/ProjectionOutputPendingBinder.pw` and
`ProjectionUnrelatedResultBinder.pw`
are whole-check controls for distinct pending and known projection inputs,
declared in `test-source-graph-programs.py`.
