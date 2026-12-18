---
id: com-yeua
status: open
deps: [met-c1pg, com-to2g, com-ew3i, com-x7ql, com-8uik, met-1yd7, met-tb7u, met-r3us, met-9ym8, met-g2x4, met-ia2q, met-ajht, met-6s5c, met-eqw2, met-5lik, met-uqzw, met-mb9u, met-un2r, com-ctl6, met-jjsi, met-iv6d, met-gjxo, met-auj6, met-o5z0, met-3qrc, met-mfx2, met-m3ea, met-vdv1, met-pbzn, com-q41h, com-gqgo, com-rszh]
links: []
created: 2026-11-02T21:30:19Z
type: task
priority: 1
assignee: Koji Murata
tags: [diagnostics, frontend, driver, verification]
---
# Carry producer failure domains to compiler rejection consumers

## Current boundary

The current normal-suite residual is 188 failures at compiler `b51b28f19`
([comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/normal-after-lowering-alignment.json)).
The [producer reconciliation](../../../evidence/rejection-domains/diagnostic-domain-implementation/residual-producer-reconciliation.json)
groups the residual by first diagnostic and producer site. Most reject cases
refuse correctly and fail only because their producer does not establish
Source. This task moves them one finite producer slice at a time. Run
failures that no open issue names are assignment input for
[com-lbnc](com-lbnc.md) and [com-x7r3](com-x7r3.md), not work of this task.
The paragraphs below describe earlier checkpoints.

The latest whole reconciliation ran 3,346 fixtures, with 229 residual
failures, three newly resolved return refusals and no new fixture failures.
Comparable remaining diagnoses and classifications match the baseline. A
separate internal architecture test passed after a test-only update on the
same compiler. Reconcile residual ownership against the current producer
and consumer before closing this task.
[Whole evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json).
[Return evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/return-target-refusal-verification.json).
Use the [worklog](../../../agents/worklog.md) for current carrier and retention.
com-ntm8 retains older masked-oracle work, and met-wuzv owns public verifier and
foreign-corpus coherence.

The two residual part rejects without an error diagnostic are
`extension_bundle_crossmodule` and `trait_subject_cycle_extension_crossmodule`.
Both ran with only the same standard-library warning. Their expected rejection
depends on combining distinct extension declarations and is already tracked in
[met-bejv](met-bejv.md). The receiver-signature failures include the previously
reproduced symbolic-argument and binder cases tracked in [com-3jtd](com-3jtd.md).

The prior 229 failed fixture receipts contain 35 run, 172 reject and 22
part-reject cases. At the newer `fcf526b9d` fixed-point carrier, the four
arithmetic-result overflow fixtures remain status 1 / complete Unclassified
in check, AOT and ORC. These exact expectations already belong to [com-xew4](com-xew4.md).
A classification change here would preserve the wrong oracle.

The four exhaustiveness controls are `empty_match_bool`, `empty_match_unit`,
`match_literal_no_wildcard` and `nonexhaustive_match`. The same carrier
preserves ten status 1 / complete Unclassified results with the coverage
diagnostic. ORC succeeds on the two unused functions in the empty-match
fixtures. Follow the actual coverage decisions from declaration recording,
statement verification and expression verification before selecting the
diagnostic handoff. [com-lujr](com-lujr.md) owns the related exhaustiveness
query's input authority, while [com-ysl5](com-ysl5.md) owns the coverage
warning's input authority. These two groups are scoped observations, not a
rerun of the whole suite.

The recording path and both verification paths construct a general
`diagnosticAt` report after the shared Boolean coverage query rejects. The
terminal channel faithfully reports Unclassified. Separately, the coverage
query discards which cases were uncovered before constructing that report.
The spec requires this detail. The existing `nonexhaustive_match` statement
and a demand-tested expression control both omit `Color.Blue` without
naming it in any of the three modes. [com-1fq7](com-1fq7.md) tracks the
coverage detail; this ticket retains the source-ownership handoff.

The coverage handoff and rendering are now verified at `c02751121`.
The shared coverage result retains exact uncovered cases through the
owned observer. Check, AOT and demanded ORC reported Source on 26 scoped
negative requests. Raw verification preserved the structured gap as
Unclassified, and retry retained its original refusal. See
[com-1fq7's verified outcome](com-1fq7.md#verified-outcome). Continue the
remaining producer/consumer reconciliation against the prior whole suite.

The normal dispatcher reran the prior 229 failed fixture inputs on
`c02751121`. Four match coverage cases resolved and 225 kept the same
verdict. [Scoped evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/residual-after-match-coverage.json).

The remaining direct `give` target diagnostic belongs to the existing
control-transfer scope of this task. Check, AOT and demanded ORC reject the
written `give` with an Unclassified diagnostic. Select the direct lexical block
once before checking the operand, retain the good target for statement
publication, and retain a typed refusal through the existing Result error
path for the bad target. Authored function, loop and closure refusals must
reach the Source consumer on demand. Raw or generated statements must
remain unclassified without authored ownership proof. Cover an invalid
operand, a valid nested value block, a discarded block result and an
undemanded closure or function in ORC. Keep diagnostics and timing under the
[control-flow contract](../../../spec/spec/03-expressions/11-control-flow.md).
Declaration-owned parameter and field defaults also retain their authored
scope through the generated body. A detached statement check, even in a
live source request, cannot issue a refusal on behalf of a direct block.
The independent review verified both fixes on `263a2126b`. Check, AOT and ORC
matched all 30 scoped controls including the generator cases. The private
frontend suite and direct stored-target execution also passed. See the
[give verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/give-target-verification.json).
Continue residual reconciliation. The two pre-existing give fixtures are
now green in the normal dispatcher.

The residual conversion cases for Boolean, float-to-integer and narrowing
casts reach `verifyCastLossless`, which returns ordinary reports for these
refusals. [com-bvfx](com-bvfx.md) owns that verifier's input authority.
Reconcile the source conversion decision, the saved cast evidence and the
diagnostic consumer with that task before moving or duplicating the check.
The `263a2126b` candidate reported status 1 with a complete Unclassified
channel in all 18 check/AOT/ORC modes for `cast_bool_to_int`,
`cast_expr_narrow`, `cast_narrow`, `cast_signedness`, `cast_float_to_int`,
and `cast_int_to_bool`.

[com-q6xg](com-q6xg.md#verification) delivered owned source refusal for
those six fixtures and for the additional cast admission controls.
Continue the remaining groups from the residual suite evidence.

The `8b4f05db3` carrier reports Source in both check and demanded ORC
for `val v: I64 = [1I64]` and `val v: Dictionary[String, I64] = []`.
The same dictionary annotation with `[:]` succeeds in both modes.
The reverse mismatches `let_scalar_as_array` and `return_scalar_as_array`
both return Unclassified in both modes. They exit from the two
`valueIsReliablyNonArray` guards in the legacy statement verifier, before
the shared value check. Coordinate with the existing helper input audit
[com-dwp6](com-dwp6.md). Trace which source compatibility operation admits
each scalar before moving the refusal to that owner. Transport its typed
failure to the owning consumer, preserving raw verifier behavior.
Keep the array and dictionary controls and cover both statement forms,
native emission and lazy demand during verification.

Both guards run before `tcCheckValue` in the same pre-publication lexical
verification pass. An isolated prototype removed both guards and their
helper. Existing full-type compatibility then produced Source with the
ordinary mismatch diagnostic, including for the global initializer. All
36 checked verdicts matched, compared with 25 at baseline. Unused lazy
return and valid array/dictionary controls kept their previous verdicts.
[Probe evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/array-compatibility-prototype.json).
The revised [com-dwp6 guarantee](com-dwp6.md#guarantee-and-scope) retires
both guards. The implementation retains typed incompatibility from the
shared value check. The preparing owner can attach the existing declaration
conversion receipt and statement-to-operand path before caching; a detached
verification cannot issue an owned event. Review identified the need to
preserve binding evidence after the failed body is discarded, to reject
inconsistent raw destination metadata, and to invalidate evidence when the
statement, scalar operand, call/field selector, or explicit view changes.
Local/global binding, authored return, and lazy demand are in scope.
The exact native suite and all 33 scoped CLI assertions passed. The
full normal suite still requires the optimized candidate; an unoptimized
full run stalled on its first compiler-source fixture.

Array-typed parameter and field defaults with a scalar still reproduce a
separate Unclassified path through the default generator's synthesized
return. `checkFieldDefaultValue` and `checkParamDefaultValue` skip the
complete compatibility check for Array destinations. The generator verifies
its synthetic `Return` later and cannot present authored return evidence.
Follow the exact `DefaultGeneratorOrigin` receipt and declaration type,
and use the ordinary compatibility result at that owner. Reconcile the
input-authority work in [com-0f8m](com-0f8m.md) before editing that path.

The fixed `b34723f85` baseline confirmed ten authored defaults rejected as
Unclassified in check, AOT, or demanded ORC, and eight accepted controls.
Whole-source modes inspect an invalid default even if the caller supplies the
argument or field. ORC checks it when the omitted value is demanded, and runs
successfully with an explicit replacement. Valid array defaults succeed in
all three modes.
[Baseline controls](../../../evidence/rejection-domains/diagnostic-domain-implementation/default-array-destination-baseline.json).
Test detached generator construction and failed-request replay separately.
Neither the generated return's shape nor the error message grants authority
for the original parameter or field.

The verified increment retains the declaration-slot origin, authored scope,
and written type with the common mismatch for the default generator.
Revalidation checks that the same slot still supplies the same expression
to that generator's one return statement. Detaching the slot invalidates the
receipt, a direct verifier reports an unclassified mismatch, and failed
request replay retains the same event. All 45 CLI assertions, the native
call-inference profile, and four execution fixtures passed. Independent
review confirmed the scoped ownership and removal of a duplicate block read.
The separate audit of the legacy default checker input grants stays open.

The Unit mismatch behind `assign_void_result` is another value-destination
refusal. `tcCheckValue` reads a recorded Unit result but decides compatibility
before the shared type relation and therefore skips the retained refusal.
Removing the early branch reaches the common relation, but also lets direct
raw checks report `Source` via the legacy no-destination fallback. The
deletion-only trial is unsuitable for adoption. The Raw Dictionary latch test
must preserve the first failure's location and unclassified domain through
the shared checker when the input has no authored operation.

Use the completed result type, including the ordinary Unit term, in the
common compatibility operation. Retain source classification with the exact
destination and its owning request. Check binding and return receipts first,
including inferred closure results, then trace the callers that reach the
no-destination branch. Default generators must retain the original declaration
slot and scope before legacy default checking can discard them. Existing
[value-checker authority work](com-mq3s.md) owns the shared API boundary and
[default-checker authority work](com-37u0.md) owns the sibling default APIs.
[Trial and follow-up evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/unit-destination-compatibility-prototype.json).

`4e5d7d48b` removes the separate Unit type decision for value checks and
uses the ordinary relation for value-bearing returns. The existing binding
and return receipts classify 20 refusals as `Source` across 51 compared
mode outcomes. The exact private native profile verified binding replay,
modified-origin invalidation and the raw Dictionary latch with empty stderr.
Independent review accepted this increment. Legacy no-destination callers
still need their own authored operation. Start with the existing generator
slot contract and compare the non-array precheck with its verified return;
keep literal bounds and lazy demand while removing the duplicate check.

`69ea4c729` removes Record's post-record default value dispatcher and both
slot checkers. Raw Record constructs; lexical preparation verifies the
generator's ordinary return and retains a mismatch with the original slot.
Abstract default checking preserves bounds validation on the expression
and sends result compatibility through its existing abstract verification.
Unit returns now also range-check their expressions. The scoped comparison
covered 123 modes, with 19 newly classified default refusals and three
correctly rejected ordinary Unit returns with an overflowing match
scrutinee. The real Raw/retained native controls, linked AOT and independent
review passed. Remaining `tcCheckValue` callers include assignment and
block yields without a destination receipt.
[Verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/default-single-value-check-verification.json).

Assignment inspection found two connected failures. The shared checker rejects
Unit on a mutable `I64` destination but returns an unclassified report. An
invalid destination such as `1I64 = 2I64` or a member of a temporary value
reaches Mid even when the RHS matches. The isolated receipt trial fixed 11
ordinary verdicts but also promoted RHS rejection for six invalid-place
controls. It is not adopted. Establish writable-place admission at the
source owner before attaching a compatibility refusal. Retain the checked
owner-bound place, exact projection/operand evidence and RHS; an outer
expression shape or reachable `Stmt.Assign` alone is insufficient. Exercise
detached verification, cache replay, in-place changes to a nested receiver,
generic preparation and lowered compound/index forms as applicable. Coordinate
the place query with [com-k3i6](com-k3i6.md) and the shared checker with
[com-mq3s](com-mq3s.md).
[Assignment admission evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-place-admission-investigation.json).

The follow-up `exprIsPlace` trial rejected the 12 literal/temporary controls
at source, but the unchanged factory-cast control lost `Source` after its
failed owner discarded the selected conversion. The test also reproduced
the earlier generic RHS comparison and the ordinary closure path. Do not
repeat place checking to interpret a refusal. Keep the positive checked
write destination or the negative evidence with the owning request before
discarding its builder. Use a shared resolved place contract for assignment
and inout, preserving call-specific exclusivity at the inout consumer and
the existing lowered writeback origins.

`3abd3c2c3` moves structural assignment admission into the owning Record
walk before RHS compatibility. The refusal retains an owner-to-statement path
and a path from the exact LHS to its obstructing expression; Verify consults
only the construction record of the matching owner. Relative LHS proof covers
Lower's reuse of compound operands. The two regression fixtures pass in check,
AOT and ORC, and private call-inference covers detached Raw verification, replay,
and same-ID replacement of the refused expression. An independent review
confirmed the active and inactive closure builder paths.

The construction record proves structural admission. The remaining destination
handoff must retain the selected root, projection and Lower writeback provenance
through the actual write capability check and RHS compatibility. Off-AST place
aliases need exact provenance before a refusal through those aliases can be
classified. A selected cast is the obstruction in this change; modifications
below that operation are outside its retained shape. Rerun the standard
and formal performance gates on a candidate containing this increment.
[Verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-structure-verification.json).

The generic bounds walk and ordinary assignment verifier both compare
assignment value types. The generic function checker calls that same verifier
with its abstract environment after the bounds walk. Remove the bounds walk's
duplicate assignment compatibility only when the verifier retains its result
under the admitted destination. In the frozen baseline, an unrelated generic
parameter makes `n = perform()` report RHS incompatibility before the
immutability of the preceding `val n = 1I64` binding. A read-only reference
projection behaves the same way.
The trial routed both to the correct permission refusal in all modes. It still
lost Source classification for a writable destination receiving Unit. A
separate opaque-literal refusal retains Source only after the RHS has acquired
its authored expression owner. Neither trial is adopted.
[Assignment compatibility evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-compatibility-investigation.json).

Two subsequent trials preserved the Unit mismatch through shared Verify.
The write-permission trial also rejected an immutable generic destination
before interpreting its opaque numeric RHS in all three modes. The native
counterexample from independent review still fails: replace the selected
local declaration at the same statement ID with an immutable declaration
after the failed owner is discarded. The suggested assignment evidence
still authorizes the stale type mismatch. A path from the assignment to the
LHS expression identifies the use, but does not identify the checked
declaration and its write capability. Both trials remain isolated.

Capture the selected storage authority where the lexical cursor is valid.
Reuse binding identity and the binding statement from resolution, field
projection identity from its checked selection, and Lower's original
getter/setter and owner path for indexed writeback. Retain a failure witness
tied to the declaration, the used projection/operand and the chain of
enclosing lexical owners. A closure's own arena ID and body do not establish
its attachment to the enclosing source. Verify direct Raw and cached replay
with the existing diagnostic interpretation boundary. Also cover closure
diagnostics queued by `--tc-log`, since the nested owner drain is distinct
from the root owner's continuation.

The binding-authority trial now invalidates same-ID changes to the
selected local declaration and detachment of its enclosing closure. Both
native mutation controls pass, and all 81 preceding mode observations
match. Keep the existing coverage for mutable locals and closure attachment.

The indexed control exposes the limit of that proof. Lower creates a
mutable `__gm` temporary for `boxes[0U64].n = value`. With an immutable
`boxes` and a compatible value, setter verification rejects the writeback.
With a Unit RHS, the trial instead promotes the inner temporary's type
mismatch to Source before proving the authored destination writable. Connect
the original place, evaluated key, generated temporary modification and
ordered writeback in the Lower producer. Consume that relationship when
admitting the destination, and pass the selected operations to Mid. A proof
of the temporary's write permission alone is insufficient. Retain the
source deltas and repros in the same
[verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-compatibility-investigation.json).
The trial stays isolated. Receiver/parameter/global authority, inferred
initializer and RHS operand identity, and nested diagnostic continuation
also remain open.

A separate executable defect in the same path is fixed by `0bd2b9b75`.
The old lowering treated an identifier key as safe to read again. An RHS
closure could change the key after the getter and redirect the setter.
The two decoders now save a key that a source write reuses, before later
key expressions run, using the existing key-temporary construction.
Integer literal context and the ordinary whole-element setter path
remain intact. The regression exercises plain, compound and nested writes
in linked AOT and ORC. A native control checks the Value-AST decoder.
[Key verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/assignment-key-snapshot-verification.json).

The Lower relationship between temporary modification and emitted setter
was exercised with native and CLI controls. Checking the recorded setter's
receiver before the inner value comparison preserves the current immutable
receiver diagnosis and missing IndexSet results. That isolated trial does
not prove the complete chain: it checks only the last setter, repeats
receiver validation, and can still run after earlier RHS refusals.
Extend the existing Access plan to an assignment update. Lower already
creates an AccessCandidate with the getter, its detached setter facet
and its original place, and Record has an entry to select that facet
before a parent operation. Preserve the ordered chain and its selected
permission and type evidence for Mid instead of attaching meaning to the
synthetic local or prechecking the last call again.

Next guarantee: after the verifier admits the destination, preserve the
selected binding or reference root, the exact semantic field/index projection
and its Lower provenance, and the destination term used by the single
compatibility check. Successful Mid construction consumes that prepared
selection. For a mismatch, retain the exact assignment and RHS with the checked
destination before discarding the owner. The diagnostic consumer checks this
evidence without another type comparison. Do not treat Raw statement
construction or a structural shape entry as write permission. Retain detached,
unused/demanded, concrete/abstract, numeric bound, read-only/reference and
indexed writeback controls. Whole-element indexed assignment remains the
selected setter operation. The new standard-reference surface stays with
[met-op15](met-op15.md).

Reconcile residual producers and existing owners before selecting another
finite child; not every failure belongs here. Message groups are investigative
hints, never Source authority. Closed dependencies alone cannot prove closure.

## Contract and audit evidence

Follow the existing diagnostics, verification and owning stage contracts. Origin: [com-6lza](com-6lza.md), [finite assignment evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json), unit `SOURCE-FAILURE-DOMAIN-CHANNEL`. Audit findings are source-backed unless the referenced evidence explicitly records executed controls; no product repair or GREEN is implied.

## Ownership and finding

Current mixed service/CLI Failure/status1 cannot soundly discriminate intended source rejection in existing finite negative consumers. Add a fail-closed producer-owned discriminator through returning service/cache/terminal adapter for named cases; do not derive class from final text. Exact external carrier/API representation must be chosen and documented within current diagnostic/driver contracts.

Finding references: SERVICE-DOMAIN-LOSS consumer distinguishability, rejection-domains80controls/32false-success.

## Covered source boundary

- CheckedProgram CompilerSessionResult/ProgramCheckResult/Result caches
- Compiler compileSource/runCheck/runProgram adapters
- DeclarationProgram and PreparedProgram typed origins before conversion
- normal reject/partreject, expose18, ASan B channel integration; gen channel is separately consumed by com-k4c9

## Guarantees and scenarios

- Returning source rejection vs wrong-session/raw invariant/implementation-limit/tool-input failure with same rendered Error/status are distinguishable.
- Drain/repeat failure keeps its origin; internal default/unclassified fails closed.
- Actual process adapter controls cover silent1, internal1, status2, signal, timeout, diagnostic then signal versus correct source rejection.
- Define minimal typed/per-run channel and its lifetime; public status or callback ABI changes require explicit documented decision, not implicit adoption.

## Excluded

- No compiler-wide blanket panic rule or stable public diagnostic serialization mandated.
- No source semantics or all-runner expansion.
- Parent audit classification is evidence, not this product channel.

## Completion

Inspect the pinned finding and current owner preconditions before implementation. Establish meaningful RED for the exact defect and preserved positive/boundary controls, then repair producer through final consumer and remove competing interpretation. Verify all returned exits/publication obligations in scope, run affected gates, obtain independent review, and record revisions/results. Do not close from added checks or audit assignment. No mass panic conversion, surviving-host recovery, changed public CLI code/format or unspecified syntax policy is authorized by this ticket; request any required decision before adoption.

Actual accepted admission connections are recorded in [dependency adoption](../../../evidence/compiler-failure-audit/dependency-adoption.json), after scope/cycle review. Product repair and gates remain outstanding.

## Frontend and Syntax Failure Audit Intake com-6lza

- `SOURCE-DOMAIN`: Newly registered existing com-yeua exact unit already covers returning/cache/CLI origin; do not create duplicate D1 catchall.

Exact scopes/scenarios/exclusions are in [finite intake](../../../evidence/compiler-failure-audit/frontend-syntax-owner-candidates.json); adopted paths are in [assignment](../../../evidence/compiler-failure-audit/frontend-syntax-owner-adoption.json). Preserve existing owner scope and unresolved policy boundaries. This is audit intake, not product completion.

## Adopted Failure Policy

The [diagnostic contract](../design/diagnostics.md#input-failures-and-internal-invariants)
now permits panic only for genuine contradictions of established internal
invariants. Ordinary invalid source/input/tool/limit and validator refusals
remain typed failures. Existing generic internal wording is not proof of that
precondition; unresolved classification must fail closed as non-source failure.
Preserve the domain through returned/cache/terminal consumers and the named
negative-test lanes. An abort/crash/timeout never counts as correct source
rejection, even after an expected diagnostic. No public exit-code catalog or
protocol was selected by this policy; retain the existing explicit interface
decision boundary. Implementation and actual consumer RED/GREEN remain open.

## Execution scenarios

Keep the original producer-to-consumer scope. First establish a typed domain on
returning diagnostic values with an unclassified, non-source default. Equal
severity/location/message must not imply equal failure domains. Rendering must
remain nonterminal and preserve the human output. Then classify the named actual
producer branches and preserve domains through request/cache/stage conversions,
before implementing a private per-invocation result channel in terminal adapters
and consuming it in the existing negative lanes. Public exit codes, diagnostic
text and ORC callback ABI remain unchanged; any required change retains the
explicit decision boundary above.

Required controls: equal rendered source/internal/input/tool/limit failures;
unclassified default; warning versus failed request; repeat/drain/cache retention;
source parser/check rejection versus missing input/raw owner/limit/tool failure;
actual normal/expose/ASan B consumer with silent1, internal1, status2,
signal/timeout and expected diagnostic followed by abnormal termination. Reuse
com-fsuq's saved80 controls and keep gen consumption in com-k4c9. API tests are
necessary but do not replace real producer/CLI/consumer integration or scoped
independent completion review.

## Current implementation checkpoint (not closure)

Typed FailureDomain and fail-closed diagnostic values are implemented. Existing
rendered text remains unchanged. Meaningful source/input/stage-conversion REDs,
source owner cache repeat/drain controls and GREEN on both the fixed old carrier
and the freshly rebuilt compiler are recorded in
[the implementation checkpoint](../../../evidence/rejection-domains/diagnostic-domain-implementation/README.md).
Standard build 20261105T164302-build-d0fd8b passed with unchanged inputs. No
whole profile, fixed point, formal performance or final consumer completion is
claimed. The checker is explicitly a manual scoped probe pending the complete
channel/consumer integration; the task remains in_progress.

Remaining: producer classification beyond the named initial return/global-access
and missing-root-input branches, including validating the fixed parser contract;
CompilerSession/ORC and all named retention/conversion boundaries; the private
per-invocation result channel and actual normal/expose/ASan B consumers; required
validation and independent task completion review. Parser text saying
unsupported is not a classification oracle: current spec/02 explicitly excludes
multi-scalar character literals until Grapheme is defined. Preserve unknown
origins rather than guessing from wording.

## Authorized ABI Refusal Distinction

The user authorized checking the eight managed expose inputs against actual
backend support, correcting their tests, and recording future support. Preserve
all18 cases: six source-exposure restrictions and four conflicting external ABI
cases require Source; the eight Buffer[I64]/Ref[I64]/String/Array[I64] parameter
and result cases require precise Limit, normal exit1, intended ABI reason and
no sanitizer/supervisor failure. Ordinary reject/partreject and ASan B source
lanes remain Source-only. Do not accept arbitrary non-source failures or tag an
implementation restriction as a language prohibition. No skip or deletion.

The source-owned boolean support query first obtains checked final destruction;
its failed contract/ABI queries propagate their original domain, while its
explicit supported-subset false result produces Limit. Preserve supported scalar,
pointer, narrow integer/F32 and native O0/O2 controls. Controlled doubles must
cover Source/Limit cross-substitution, wrong reason, status/signal/timeout,
sanitizer and missing/malformed channel. The original 80 RED and subsequent88
controls remain historical evidence, not proof of this amended contract.

[met-2qbc](met-2qbc.md) owns future managed/unique C exposure eligibility and
ownership decisions, separately from repr(c) aggregate layout com-042v. Future
support is not a new prerequisite for phase three. Precise refusal and preserving
existing positive ABI behavior remain required here. The previous WIP channel
checkpoint is retained in meta; these tasks remain in_progress and unclosed.

## Scoped Exposure Classification Verification

The [approved finite correction](../../../evidence/rejection-domains/diagnostic-domain-implementation/managed-abi-correction.json)
records meaningful fixed-candidate RED, new build20261106T024018-build-0778a6
with unchanged inputs, actual Source10/Limit8 and C/Plew/Clang/O0/O2 positives,
96 controlled domain/status/reason contrasts and CLI regression7. Independent
managed_expose_refusal_review accepts this finite correction, including exact
old/new eight inputs and producer preconditions. No skip/deletion or new ABI
support. met-2qbc remains future work. This is not completion of this task:
remaining producer/classifier integration, runner controls and applicable gates
plus independent whole-task review still apply.

## Scoped Type Producer Checkpoint

[type-domain-checkpoint.json](../../../evidence/rejection-domains/diagnostic-domain-implementation/type-domain-checkpoint.json)
records source type/literal producer RED→GREEN and fresh API checks. A discovered
raw counterexample compared an unowned nominal to a builtin and falsely produced
Source. I64/F64/function/record contrasts in both directions now remain
Unresolved before shape/sendability/conformance decisions; ordinary and generic
value checks retain non-Source refusal. Compatibility owns this decision and
resolves a legacy nominal owner once, rather than classifiers correcting it.
Independent review accepts the finite source/API checkpoint only.

The real production reject observation preserves all150 prior passes and reaches
342/1068;726 remain failures, not skips or accepted refusals. The normal-dispatch
internal valid-rejection double now emits the private channel; all160 unchanged
control assertions pass. Other producers, named retention/conversion boundaries,
instrumented ASan B and whole-task completion verification remain outstanding.

## Scoped Field Visibility Checkpoint

[visibility-domain-checkpoint.json](../../../evidence/rejection-domains/diagnostic-domain-implementation/visibility-domain-checkpoint.json)
records same-fixture producer RED→GREEN and fresh API4 probes. Known private
read/write/pattern and pub(get) setter refusals are Source at the four existing
producer sites. Unknown owner/field behavior and visibility/order are unchanged.
Public getter and same-module private access remain accepted. Independent review
accepts source changes and fresh API only. Actual normal reject classification
preserves342 prior passes and reaches388/1068, with680 failures retained.

Classification caution: current FrontendInput.Text parses only its root, without
the File branch's dependency discovery. Missing factory messages through that
path do not establish source invalidity. Initial dependency/stdRoot setup errors
are excluded from RED; the final cross-module fixture uses File graph admission.
Text graph support is not added by this increment. Parent completion, other
producers/retention, instrumented ASan B and all final gates remain outstanding.

## Trait-Cycle Repair Prerequisite

[met-c1pg](met-c1pg.md) owns the two confirmed defects: malformed graph inputs
are not diagnosed at their validity boundary, and unresolved/invalid identities
can be used as cycle evidence. It is an actual prerequisite of this task, with
com-x95z supplying the existing symbolic-projection admission conclusion.
The user approved filing this repair after clarifying both responsibilities.

[Executed raw evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/trait-cycle-admission-blocker.json)
retains the three counterexamples; current raw diagnostics remain non-Source.
No Source annotation has been applied to the cycle/growth branches. Do not
classify those refusals until met-c1pg establishes the input/comparison contract.
Then finish this task's source-domain retention and real consumer integration;
met-c1pg does not close this task or substitute for the channel/consumer gates.
TraitCycleFailureDomains remains intentional WIP RED pending that paired work.
See [task/dependency adoption](../../../evidence/rejection-domains/diagnostic-domain-implementation/trait-cycle-task-adoption.json)
for the checked graph and planning review; no implementation is certified there.

## Nested Conditional-wrapper Source Refusal Control

The newly maintained reject fixture
`associated_condition_normalization_nested_missing` exercises an actual source
where-condition refusal through nested projection/conditional conformance.
[Execution and independent review](../../../evidence/rejection-domains/diagnostic-domain-implementation/nested-conditional-wrapper-controls.json)
show check/lazy exit1 with the intended where diagnostic but an unclassified
private receipt; normal reject reports FAIL(classification=1). Good and
Required-added controls pass, so this is not arbitrary invalid raw input.
Keep this source producer/transport case within the existing domain-classification
work; do not weaken com-fsuq's consumer or tag unrelated failures Source. The
location currently points to the requirement declaration, and lazy refusal adds
ORC wrapper diagnostics; neither is certified fixed by this test addition.

## Aggregate Partial-Move Producer

An exact negative-worker replay of the prior normal suite's 743
classification failures on c41653f1 returned 739 Unclassified, one
Internal, one Limit, and two successful compilations. The accepted
cross-module extension cases remain owned by met-bejv. Preserve the
other dispositions separately; Unclassified is not a proof of an
established source violation.

Scope of this increment is spec/11's refusal of aggregate partial move.
The shared ownership verifier establishes the violation for explicit
moves and selected consuming method receivers. It now issues Source at
that boundary. The explicit-move arm no longer repeats the same check
after this verifier succeeds. No other refusal changes domain.
Five existing fixtures and the new consuming_receiver_partial_move
fixture changed from Unclassified to Source with identical diagnostics.
Three positive controls preserved their outputs. Independent review
confirmed both producer routes and the redundant reread removal.
The full candidate gate and broader producer work remain open.

## Source Control Transfer Producers

Two existing lexical checks now classify proved source violations at their
owners: an explicit return in a declared diverging function or closure, and a
statement following a source control transfer. Owners, completion facts and
diagnostics are unchanged. The analytical execution path still uses its warning
and records source-valid statements.

The exact c41653f1 candidate and the diagnostic rebuild were compared with
the negative worker's owned channel. All 25 existing targeted fixtures
changed from Unclassified to Source and kept byte-identical stderr and
their required diagnostic reason. Four JIT output controls passed,
including warning-only loop reachability and a covered match arm.
Independent review confirmed that synthetic/analytical branches do not
become source errors and no internal-context branch changes domain.

## Callable Registration Conflict Producer

The shared declaration registration now reports Source only when the
comparison produces Possible overlap in the same callable bucket. The
Unproved, AnalysisLimit, and preexisting assembly/provided-copy routes do
not use the new classification. On the revised diagnostic build all 14
affected negative fixtures kept their exact diagnostics and became Source.
The ordinary and trait dependent-structural positive overload fixtures
kept their output. Independent review accepted the registration boundary.

A separate trial on the default-factory diagnostics passed its 15 matching
fixture reasons, but review found that a synthesized empty construction may
lack a written construction site. The trial is not adopted. Retain the
nominal owner's proof and the written construction's actual lexical origin
before classifying this missing-access case. Keep the unproved cases out
of the Source lane.

## Resolved Identifier and Value-Place Producers

Use the existing value-binding predicate across generic and ordinary source
checks. Only resolved non-value classifications produce Source; an unfilled
or unknown binding is a compiler failure. For overlapping inout arguments,
attach Source to proved value-place conflicts only. Shared-place classification follows the adopted same-reference-place rule
once the producer matches that rule by resolved binding (com-to2g).

The diagnostic rebuild makes 28 of 29 focused cases Source and keeps all
29 stderr streams byte-identical. The remaining shared-cell negative
(overlapping_inout_ref_self) stays Unclassified pending the stable-cell
proof. Four accepted JIT controls pass. The initial all-place trial is
superseded by the independently reviewed narrowed candidate.

## Selected Where Refusal Classification

Both trait_subject_arity_confer and
associated_condition_normalization_nested_missing were traced in check,
AOT, and lazy to the missing proof in prepareCallTemplateConstraints.
[Producer trace](../../../evidence/rejection-domains/diagnostic-domain-implementation/where-source-producer-trace.json).
The missing-proof branch consumes the retained recipe for a written
source operation and requires a valid subject and registered trait owner.
The private locator receipt originates in semantic Record, not in arbitrary
raw template keys or result recipes. Raw append cannot issue it. Raw
replacement or direct recording and expected-result template mutation
revoke it; internal refinement cannot promote a raw row. The general
semantic Record API still owns its expected-type analysis and is distinct
from bare template storage mutation.

The diagnostic candidate passes both real source error inputs in check,
AOT, and lazy. The grouped 49-case check preserves exit 1 and the exact
expected reason in all cases and produces Source in 46. Two unclassified
cases come from the separate iteration diagnostic owner. The third,
trait_via_stronger_target, is a generated delegation call with no written
call span. Preserve classification fail-closed there until the authored
via declaration supplies the diagnostic provenance. The native control
covers raw append with and without a matching expression, raw replacement
of an authored call, and the public direct recorder's substitution path.
The latter three demonstrated incorrect Source in successive intermediate
builds. All corrected cases retain the same reason and remain non-Source.
A wider existing synthetic evidence fixture remains at its baseline
failure; it has not been edited as part of this correction.

## Iteration Producer Boundary

Compiler 76a15cb2 records the lowered source `for` and its iterator
expression together. Record uses that origin when the checked operation
has no applicable iteration protocol. A selected operation without result
evidence and a raw duplicate statement keep their non-source domain.
Compiler cbf8b74f applies the same boundary to the existential interface
check before selecting the iterator. Closed-recipe rechecks have no source
publication authority.

[Executed controls and reviews](../../../evidence/rejection-domains/diagnostic-domain-implementation/iteration-source-refusal.json)
cover the 22 known classification failures in these two iteration branches,
the original rejection reasons, check/AOT/demanded JIT, undemanded JIT,
positive iteration and an authored/raw native contrast. Cursor/Item
compatibility and existential type formation remain distinct from this
classification. Ownership/API work remains with [com-03ra](com-03ra.md)
and the unresolved formation question with [com-nsv6](com-nsv6.md).

The neighboring delegation cases are now covered by [com-6esv](com-6esv.md).
Its final candidate preserved 20 exact Source refusals across check, AOT,
undemanded ORC and generation.

## Rejection Classification Refresh

The diagnostic build from implementation revision `47085e32`
(SHA-256 `0b5f6ce279818350bc526ca5a19ccd7c0a395b07f47904914eb263c6765b855a`)
replayed all 1,171 flat reject inputs through the private terminal channel:

| Terminal outcome | Cases |
|---|---:|
| Source | 672 |
| Unclassified | 496 |
| Internal | 1 |
| Signal with no terminal record | 2 |

This is the flat rejection corpus on an unoptimized diagnostic carrier.
The Internal result is the known `blanket_headless` case in
[com-wka4](com-wka4.md). Both signal cases reproduce on the preceding
unoptimized carrier: `nominal_newtype_projection_limit` and
`overload_structural_analysis_limit`. The prior optimized fixed-point
carrier reports a completed Limit and Unclassified respectively. Neither
outcome on either carrier meets normal Source rejection.

The three existing async borrowed/inout parameter fixtures supplied RED:
the declaration checker rejected all three with their existing diagnostic,
while the channel completed as Unclassified in check, AOT, undemanded ORC,
and gen. The checker now looks up the written signature receipt for the
exact rejected declaration on the failure path. Same 12 reasons and failure
statuses, now Source. Five positive ORC controls passed (ordinary async,
owned input, suspended delegated copy and move, and synchronous receiver).
An isolated native Frontend probe copied the rejected function and its
parameter data to a fresh declaration ID without an authored signature.
The authored original returned Source and the raw duplicate did not, with
the same diagnostic text. Other parameter-mode reasons are unchanged.

The largest remaining report families start with bare method ambiguity (19),
missing applicable method (13), arithmetic conformance (12), and normally
completing value blocks missing `give` (11). These are clusters by printed
reason for triage; the corresponding producer must establish the fact and
source origin. This is neither a full suite nor completion of this issue.

### Existing fixture stops at the wrong rejection

`unique_shadow_cliff_use.pw` was introduced by `62e495f3` to check that an
outer unique owner does not revive after an inner declaration shadows it.
The diagnostic and the optimized fixed-point candidates both reject line
9 for a normally completing value block without `give`, even after the
final read is removed. Replacing the bare block with `if true { ... }`
isolates the intended property: the final read is rejected at line 13 as
use after move, and removing it makes the program pass `--check`. The
fixture has no reason golden. Keep it out of the missing-`give` evidence
until its test intent is restored. The fixture itself is unchanged.

The subsequent specification decision is tracked by [com-j8k0](com-j8k0.md).
[com-ew3i](com-ew3i.md) owns bare blocks and [com-x7ql](com-x7ql.md) owns
nested unique shadowing and the combined success fixture. Both are
prerequisites here; this fixture is not a missing-give control.

### Missing-give producer checkpoint

The migrated shadowing fixture now runs successfully under
[com-x7ql](com-x7ql.md). The other ten original cases return the same
diagnostic and normal failure status, now with Source: ten in check,
ten in AOT, and four in demanded ORC. Six undemanded ORC inputs still
succeed. An additional if-chain case changed from Unclassified to Source
in check and demanded ORC. Three successful standalone and shadowing
fixtures retain their ORC output.

The two Lower paths record the exact block-to-value-expression relationship,
excluding the directly discarded standalone block. Record decides the
violation once and uses that receipt only to decide the failure domain. A
native producer probe rejects raw block and expression substitutions with
the same message and no Source, including when the exact authored
standalone expression and block are reused in a raw value position.
Independent re-review verified that distinction in both Lower paths.

### Bare ambiguity producer survey

The 19 baseline check inputs all return Unclassified. A diagnostic-only
replay separates the same printed message into two matching-provided
candidate failures and three gated-source failures in findMethod, plus
14 conformance proof admission failures in requireConformanceProof.
Establish the origin of each actual request before classification.

[Producer replay](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-bare-ambiguity-producers.json).

The three-mode replay locates the proof failures more precisely. In check
and AOT, all 14 come from the Requirement branch of
checkStaticMemberObligation. In ORC, nine come from the Requirement branch
of selectStaticMethodTemplateCall and five complete without requesting the
failing body or operation. Both failing paths ask instantiateBoundProof to
resolve a concrete member-dispatch witness from a recorded requirement.
This is distinct from first-concrete SourceAdmission checks for where
clauses. Both preparation paths must carry the same authenticated source
operation to diagnosis. Unauthenticated raw requests and unrelated proof
failures remain separate controls. The five direct lookup cases take an
instance route (four) or the associated route (one) in all three modes.

### Concrete requirement ambiguity classification checkpoint

The declaration and ORC requirement paths pass the retained operation key to
concrete witness preparation. Only an Ambiguous proof-query result reads
that origin. The selected operation must match its published source identity
and satisfy the existing call-proof provenance check. The shared diagnostic
preserves its wording, anchor, status and channel. Raw proof queries retain
their default domain.

Matched check and AOT each classify 14 Source, and ORC classifies the nine
demanded failures while retaining five successful undemanded inputs.
The separate lookup failures remain Unclassified. Suppressing publication
of source provenance in an isolated build retains the same rejection and
Unclassified for four representative inputs in check, AOT and ORC.
Independent review covered the proof result, provenance and both consumers.
The subsequent diagnostic factoring was independently re-reviewed.

### Ranked method ambiguity classification checkpoint

Both Lower paths record the authored method expression identity. Internal
expression-checking paths retain that identity into ranked lookup. The
public raw lookup signatures still supply no source origin. The producer
checks the exact selector and argument range, and generated rewrites cannot
gain authority from a span inherited from the original expression.

The 19-case replay agrees on terminal status, channel and first diagnostic
line. Check and AOT each classify all 19 as Source. ORC classifies 14
demanded failures and preserves five successful undemanded runs. Three
normal source programs pass check and match their ORC goldens. A native
producer probe distinguishes the valid authored lookup from an unregistered
raw expression with a span, different arguments and a registered synthetic
call. Independent re-review confirmed the raw API boundary and fallback
propagation.

The next baseline cluster with the same printed missing-method reason
contains 13 check rejections. Some are compiler-internal fixtures, so use
their intended assertions and the actual rejection path before deciding
whether a source diagnostic applies.

### Missing-method and member visibility checkpoint

The Record rejection paths classify an authored missing-method call only
with the recorded method identity, exact selector and arguments, a valid
receiver term, and no synthetic call-site marker. A selected private
method instead uses the failed visibility check and the authored call.
The raw visibility helper retains its previous diagnostic and domain.

For the 13-input replay, check and AOT each produce 12 Source failures,
while ORC produces nine demanded Source failures and three successful
undemanded runs. The synthetic factory shape in
mid_source_state_unchecked_factory remains Unclassified in all three
modes. Classify it with authored factory construction, preserving the
separate Lower origin for rewritten expressions.

The two compiler-internal selected-call privacy fixtures now use typed
inputs and test one private API each. Their existing goldens pass in check
and AOT. In each isolated mutation, exposing only the targeted API made
its fixture pass. Three successful source controls passed check and ORC,
and the change passed independent re-review.

[Producer replay](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-missing-method-producers.json).

### Binary arithmetic witness rejection checkpoint

A diagnostic-only probe places all 12 check/AOT and nine demanded ORC
failures in the existing arithmetic-legality rejection. Lower now retains
the exact arithmetic operation and operand IDs for written infix and
compound assignments. The checker requires that receipt, the published
operator template and its exact result recipe, and available receiver and
right operand terms before attaching Source. The operator template writer
is module-private, and raw template replacement revokes source publication.
The failure path does not repeat witness lookup.

The final candidate matches the baseline stderr, exit and terminal channel
across all 36 executions. Check/AOT each report 12 Source, and demanded
ORC reports nine Source. Three undemanded ORC inputs still succeed. An
isolated build with source-operation publication suppressed produces eight
same-diagnostic Unclassified failures and one unchanged lazy success
across three controls. Five successful operator and compound-assignment
controls pass check and ORC. Independent re-review found no remaining
blocker for this slice. This does not extend to ambiguous Pending causes
in other selection paths or to comparison, unary, and synthetic operators.

[Producer replay](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-arithmetic-rejection.json).

### Construction and named factory checkpoint

Compiler f5fd1c7c retains the exact written construction and source location.
Authorized contextual typing, default completion, and named rewriting refresh
the receipt only when the incoming expression still matches. Default factory
visibility requires the loaded lexical site and the selected nominal owner.
Named factory failure also validates the retained rewrite serial and original
argument payload. The public raw visibility path keeps its prior domain.
Default-field ranges retain the arena's existing immutable-slice contract.

Check and AOT each classify all 12 previously Unclassified fixtures as
Source. ORC classifies 11 reached refusals and keeps the undemanded helper
successful. All 36 runs retain identical stderr, status and terminal
channel. Six positive construction controls pass check and ORC. Same-ID
Make and Method replacement was checked in a native origin control, and a
named argument-pool mutation kept the original refusal Unclassified.
Independent re-review found no blocker within the supported boundary.

[Replay and controls](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-factory-rejection.json).

### Declaration call-access checkpoint

Against 34b75f5a the 11 receiver overlaps went through declaration access
in check/AOT and all six reached ORC cases. Five ORC cases were undemanded.
An isolated declaration-only prototype also made the six borrow overlaps
Source in check/AOT and the three reached ORC cases. Across the 51 runs,
stderr, exit status and terminal channel were identical to baseline.

The prototype was not adopted. Independent review found a falsifier by
inspection: cache a valid disjoint call via `MidFunctionTemplates.body`,
replace its canonical argument to alias the read receiver, and request that
body through a fresh `DeclarationBodyRequests`. A genuine symbolic key still
exists, so key attribution alone cannot classify the mutated operands.
The native probe reproduced the counterexample: the first declaration
request accepted the disjoint source; a fresh request on the changed cache
returned typed ConflictingReceiverAccess with Source instead of Unclassified.
The repair must tie
the conflict to the operands emitted by the source builder and retain the
typed local-access error. Check both the raw verifier and cached-request
boundary, including preservation of ordinary disjoint source calls.

[Probe replay](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-call-access-rejection.json).

A second prototype captured the finding while the builder still owned newly
lowered operands. All 51 comparisons passed and the native cached-argument
mutation returned Unclassified. The prototype remains exploratory. Review
found a public write path for the receipt and repeated CFG/access scans of
successful bodies. A numeric canonical body ID alone is also insufficient
proof across sessions. Preserve the result through a sealed builder/request
boundary with one ordinary declaration access evaluation; keep existing raw
verifier input as a separate boundary to exercise. The exact authored and
cache-mutation checks belong together in the declaration-demand fixture.

Compiler 82fe7185 uses one local access scan for normal declaration
requests. Its fresh path consumes its own builder result; the raw analysis
keeps its own unclassified result. On a cache-hit conflict, the request
replays the frozen source into an isolated arena and compares the receiver
and argument modes and storage places as well as the call site and conflict.
Both request and template caches check source session before reuse. Their
zero-argument factories no longer expose private cache initialization.

All 51 comparisons passed again. The native declaration-demand fixture
covers fresh and warm source conflicts, disjoint-to-conflicting mutation,
a same-kind conflict with different storage roots, wrong-session caches,
and retry after rejecting a foreign template. Independent re-review found
no further scoped blocker. Formal self-host and full-suite verification
remain pending for this revision.

### Associated declaration bounds checkpoint

Baseline a01aa74e returns Unclassified for ten associated declaration bound
refusals in each of check, AOT and ORC. The missing-proof branch in
`checkAssociatedBounds` is the producer. An isolated prototype authenticated
the selected binding and trait clause, matching all thirty baseline messages,
exit statuses and channels while reporting Source.

Independent review identified dependencies also present in the query: sibling
associated outputs, target arguments, and local declaration assumptions. A
native probe changed only the sibling `Item` binding used on the right of
`Cursor[Item = Item]` and obtained Source from the direct recheck although
the original List implementation was valid. This falsified the prototype.
The next candidate must separate a private, fresh source-declaration
admission from raw rechecks, including the early callable-form path.
Check native mutation plus normal diagnostic and valid conformance controls.

[Replay and native counterexample](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-associated-bound-rejection.json).

Compiler d1eb1dc9 constructs Comp inside new owned frontend entry points.
Only that private path supplies SourceAdmission to the associated-bound
query. Caller-owned analyzers and public rechecks use Raw. The mode also
passes through early callable-form evidence and parent recursion. The old
public callable evidence signature remains as a raw wrapper.

Final candidate retains diagnostics/status/channel across all 30 original
runs. Added defaulted and inherited-parent witness controls pass all four
check/AOT/ORC/gen modes. Four positive fixtures pass check and exact ORC
outputs. The native domain fixture verifies healthy List, changed sibling
output, and prepopulated raw state; its native build precedes the final
compatibility-wrapper restoration. Source entry structure passes its
architecture check. Final independent re-review found no scoped blocker.
Formal self-host and whole-suite gates remain pending.

### Free call applicability checkpoint

Baseline c64b0c94 reproduces ten unclassified free-call refusals in check
and AOT, and three reached ORC refusals. Seven ORC helpers remain
undemanded and successful. An isolated authored Call/Arg receipt prototype
preserved stderr/status/channel in thirty runs and classified the reached
refusals as Source.

The prototype was not adopted. Independent source review identified a
single-field counterexample to execute next: a valid authored free call
can receive CachedCallee.NoStaticCallee through public typeCache. The
resolver then skips selection, and the unchanged written-call receipt
misclassifies its failure as Source. Attribution must include the
selection-failure producer. The prototype also added an owned argument
array per authored free call; its performance cost has not been measured.

[Replay and remaining control](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-free-call-rejection.json).

The single-field counterexample is now executed natively. A healthy copy of
the same admitted source accepts `accept(value: 1I64)`. Changing only that
call's `typeCache.callee` to NoStaticCallee before body preparation causes
the receipt prototype to return the original refusal as Source. The next
repair must retain the actual negative selection producer, and distinguish
freshly established absence from a cache assertion. The source text and
native stdout are preserved in the linked evidence.

Compiler abb4d895 issues a negative-selection receipt only after the resolver
actually queries visible free functions and finds none. Failed consumers
check the authored Call shape, original argument range, source owner and
retained argument fields. A raw NoStaticCallee assertion cannot issue it.
Successful calls retain only a scalar origin; argument copies are limited
to actual missing selections.

All thirty original comparisons preserve stderr/status/channel; check/AOT
each report ten Source failures, ORC reports three and retains seven lazy
successes. Native entry controls pass for repeated authored refusal and the
healthy-call cache mutation. Five additional native controls exercise the
classifier directly for altered owner/Arg/parent, raw copy and synthetic
registration. They are helper-boundary tests, not full entry replays.
Closure shadowing and a generic default witness pass check and exact ORC.
Independent final re-review found no remaining scoped blocker under the
immutable declaration/AST payload contract. Formal self-host and broad
suite validation remain pending.

### Comparison checkpoint

Compiler 7f1647a8 registers the six authored comparison operators in the
existing binary-origin producer and uses the arithmetic attribution check
at the definite compareNeedsTrait refusal. All 27 baseline comparisons
preserve text/status/channel. Seven check/AOT refusals and four reached
ORC refusals are Source; three ORC cases remain undemanded successes.
The isolated carrier with source operation publication disabled keeps
all refusals Unclassified. Three positive fixtures pass check and exact
ORC output. Independent source review found no blocker for this branch.

Two original cases remain Unclassified: match_value_pattern_type uses
a generated comparison and nested_array_noeq fails at selected operator
bound obligations. These are still required work within this task.
Formal self-host and whole-suite gates remain pending.

[Replay and publication control](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-comparison-rejection.json).

Compiler 47f4f342 also transports authored binary provenance when a selected
operator's implementation bound has no proof. It reuses the original
operator diagnostic and its location. Final comparison replay has eight
Source failures in check/AOT and five reached ORC failures; generated
match_value_pattern_type remains Unclassified. All 27 text/status/channel
comparisons pass, source-publication-disabled failures remain Unclassified,
and three successful check/ORC controls pass. Independent review found no
scoped blocker. Pending operator routes and formal final validation remain
outstanding.

Compiler 6c0de400 retains authored value-pattern row identity, value
expression and original offset. Record can authenticate the generated Eq
only against that retained row; raw arm copies have no authority.
All 27 comparison replays preserve exact baseline stderr/status/channel,
with nine Source refusals in check/AOT, six reached ORC refusals and three
undemanded successes. Four positive value-pattern fixtures pass check and
exact ORC output. An isolated carrier copies the same arms through raw
pushMatchArms: three modes retain the refusal reason/status/channel as
Unclassified. Its copied row uses fallback line 1, recorded separately from
the authored exact-location replay. Independent source review found no
scoped blocker; legacy value-AST lowering was inspected, not independently
executed in this increment. Formal final gates remain pending.

### Source-bound ambiguity checkpoint

Nine baseline cases comprise four viewed-constraint queries, four general
pattern queries and one instantiated proof query, as verified by isolated
producer markers. Compiler 7d2e9878 preserves the ambiguous result at the
saved call-constraint consumer and applies its existing source receipt.
Found/Missing behavior and the single proof query remain unchanged.

All 27 comparisons retain baseline text/status/channel. Four check/AOT
and three reached ORC refusals now have Source. The publication-disabled
carrier keeps all refusals Unclassified. Three valid proof-path controls
pass check and exact ORC output. Independent review found no scoped blocker.
Four general pattern consumers and one instantiation consumer remain
required work. Formal final gates remain pending.

[Replay and producer trace](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-bound-ambiguity-rejection.json).

Compiler 5deeecc6 forwards the saved call site through first-concrete
source-bound checking, including interface evidence replay. The existing
ambiguity classifier authenticates the site; the raw helper's default
remains unclassified. Five check/AOT and four reached ORC cases now return
Source. All 27 comparisons and source-publication-disabled controls pass.
Three source/interface positives pass check and exact ORC output, and
independent source review found no scoped blocker.

The internal fixture InterfaceBoxingConditions imports the compiler;
its check hit a 30-second diagnostic O0 limit. It is not counted as
validated here and still needs native/full validation. Four general
pattern-query consumers and formal final gates remain outstanding.

Compiler 3c6c13b1 closes the four general-query consumers. Additional
isolated instrumentation showed all four originate at selected static
member admission, including the fixtures whose names mention boxing.
The written member wrapper passes the original lookup origin. Admission
authenticates Method/ExtMethod selector and argument range through the
existing source marker; the public raw helper preserves its old signature
and default Unclassified behavior. The proof query is still performed once.

All 27 replays preserve exact baseline text/status/channel, now with nine
check/AOT Source refusals, four reached ORC refusals, and five undemanded
successes. An isolated omission of lookup origin restores Unclassified
for exactly those four. Three successful member-selection controls pass
check and exact ORC output. Independent source review found no scoped
blocker. Normal selected-member origin checks are bounded but performance
has not been measured; formal final validation remains pending.

### Immutable receiver checkpoint

Compiler 435be989 threads the saved method operation index to a private
receiver checker. Immutable refusal authenticates source publication,
recipe/site/expression, original Method/ExtMethod receiver and argument
range. The public raw receiver checker keeps its signature and no origin.
All 24 baseline text/status/channel comparisons pass. Seven check/AOT and
six reached ORC refusals are Source, one lazy helper remains successful.
Source-publication-disabled refusals remain Unclassified. Three mutable
receiver fixtures pass check and exact ORC output; independent source
review found no scoped blocker. Generated index_immutable remains required
work. Formal final gates are pending.

[Replay and publication control](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-immutable-receiver-rejection.json).

### Generated index-write origin checkpoint

Compiler 4fd1f1d0 retains a private receipt only at five source assignment
lowering entry points, then authenticates its synthetic serial, receiver and
argument range against the published source call. Public raw index builders
remain without source authority. All 24 immutable-receiver comparisons retain
exact stderr/status/channel; check/AOT eight and reached ORC seven refusals
are Source, with the same one undemanded ORC helper succeeding. Three mutable
index fixtures pass check and exact ORC output (six executions).

The new native IndexWriteFailureDomain fixture prints ok: ordinary source
refusal is Source while replacing the generated call using the public raw
builder yields the identical refusal with Unclassified. Its File resource
input loads ambient standard declarations and uses a U64 index. Earlier
fixture setup failures are not counted as RED or product failures.
Independent review found no scoped blocker, including the source/raw contrast.
A public signature regression from the prior ambiguity increment is repaired:
staticMemberResolution keeps its original public signature; source origin is
accepted only by its private delegate. Comp-importing native fixture compiles.
Formal final gates and com-yeua overall remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-immutable-receiver-rejection.json).

### Call-inference producer investigation

Eight existing fixtures remain Unclassified across all 24 check/AOT/ORC
executions, with exact baseline diagnostics/status/channel retained. A separate
instrumented compiler pins all eight check refusals to
checkRecordedCallLiteralArguments's Incomplete state, rather than the later
checkCallTemplateTypeArguments consumer. selectedCallParameterState currently
uses the same state for malformed saved ranges/arity and genuine unresolved
inference slots. Source publication alone cannot classify both as Source.
Next repair must preserve source-owned negative inference evidence, contextual
completion, and a raw healthy-template-to-incomplete mutation contrast. No
repair or completion is claimed by this investigation.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-call-inference-investigation.json).

Call-inference repair scenarios: preserve the eight CLI refusals and positive
contextual inference; report authored incomplete source as Source through
repeated body requests; preserve the same error as Unclassified after public
raw replacement of a healthy open source template with unresolved slots,
wrong arity, or invalid pool range. Reuse the private source publication and
recipe identity rather than storing another copy of selection/inference data.
Before implementation, the new native fixture aborts specifically at
"source inference lost its origin" with the fixed 4fd1f1d0 candidate;
preparation and native build both succeed. Product and raw controls are pending.

### Incomplete call inference origin checkpoint

Compiler b7d4c530 transports the source origin on the transient Incomplete
parameter state. Only the recorded reader can pass a private saved operation
index. An unresolved zero slot requires a valid saved substitution and exact
source publication/recipe/site/expression identity. Malformed arity/range or
nonzero invalid type references remain Unclassified; public raw query and
raw template replacement cannot grant Source. Complete substitutions avoid
provenance checks; the pool is scanned once and no parallel fact store is added.

All eight fixtures pass exact baseline stderr/status/channel comparison in
check/AOT/ORC (24 executions), now Source. Normal generic array inference,
associated result context and provided default forwarding pass check and exact
ORC output (six executions). New native fixture prints ok: cached source
refusal, healthy body, and raw zero/arity/range/invalid-TypeRef contrasts.
Independent review's missing invalid-TypeRef control was added and executed;
no further scoped findings remain. Broad/final gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-call-inference-rejection.json).

### Post-inference finite rejection refresh

Pinned b7d4c530 diagnostic carrier replays the 498 surviving previous
non-Source flat rejection inputs with --check. Candidate and every input hash
remain unchanged. Results: Source144, Unclassified350, Internal1, signal2,
accepted1. No transport timeout/error. Previous Source672 inputs are not
revalidated by this replay. The retired unique_shadow_cliff_use fixture was
removed in 747602af and is explicitly excluded, not counted as a pass.

Internal blanket_headless remains assigned to com-wka4. Both O0 signal cases
are the already recorded resource cases; neither counts as Source. The accepted
polymorphic_recursion check also succeeds with the prior 4fd1f1d0 candidate;
both candidates' AOT retains its identical unsupported-polymorphic-recursion
refusal. No new acceptance regression from the inference repair is established.
This is a diagnostic refresh, not a full suite or task closure.

[Current groups, input hashes and mode comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-post-inference-classification-refresh.json).

### Duplicate requirement origin scenarios

Reuse the private fresh-owned frontend admission boundary used for associated
bounds, generalized as FrontendDeclarationOrigin. Preserve all public raw
checker/analyzer signatures and Raw delegation. Add Source only directly after
callableDeclarationConflict returns true; propagate its failure unchanged.
Do not retain the origin on Comp or reconstruct trust from public mutable
sourceTypeUses / traitReqPool, and do not add requirement snapshots.

Scenarios: six existing duplicate-requirement fixtures in check/AOT/ORC, with
exact baseline diagnostic/status/channel; source failures through both owned
frontend constructors; same input through both caller-owned analyzers remains
Unclassified; healthy owned Comp succeeds, public requirement mutation makes
a duplicate and raw checker/admission retains Unclassified, and a fresh caller-owned analysis with a preseeded orphan requirement retains Unclassified. Keep
distinct requirement positives and existing associated-bound source/raw native
controls. The native RED on the prior b7d4c530 carrier is exactly
"source duplicate lost its origin" (exit134); setup succeeds.

### Duplicate requirement source origin checkpoint

Private FrontendDeclarationOrigin generalizes the existing fresh-owned
associated-bound boundary. Both owned constructors create Comp internally;
loadFrontendDeclarations passes authority only to private declaration admission
and duplicate-requirement checking. Public analyzers and both public checkers
retain their signatures and Raw delegation. Source is emitted only when the
shared callable conflict query returns true, without changing propagated errors
or retaining authority on Comp. No extra signature sweep or receipt table.

Six existing duplicate fixtures retain exact diagnostic/status/channel in
check/AOT/ORC (18 executions), now Source. Three distinct requirement/structural
overload positives pass check and exact ORC output (six executions). Native
TraitRequirementFailureDomain prints ok: owned entry failures, both raw
analyzers, healthy owned state then public requirement mutation, public duplicate
and admission rechecks remain distinct. The separate fresh preseeded orphan
control tests raw entry authority, not the semantic validity of that orphan.
An initial never-successful fixture incorrectly reinitialized an already
initialized Comp; that invalid test setup was removed, not counted as a product
failure or an accepted API requirement. Associated_bound_failure_domain also
prints ok after the private enum rename. Architecture guard passes. Independent
review and correction review found no remaining scoped issue. Formal final
gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-trait-requirement-rejection.json).

### Witness-result mismatch origin scenarios

Classify only the actual callableResultTypesEqual false branch in
checkConformanceMethodBounds: implementation and factory result mismatch.
The owned source conformance sweep passes existing private declaration origin;
public checker remains Raw, with unchanged signature. Preserve all signature
read/parameter/constraint failures and other mismatch reasons unchanged. No
origin on Comp, repeated proof lookup or parallel signature snapshot.

Scenarios: nine existing ordinary/associated/provided/unit/fallible factory
rejects across check/AOT/ORC; both owned and both caller-owned input analyzers;
healthy owned Comp then a real witness-ID pool mutation to a different
well-typed same-selector method with the wrong result, verified through both
public method-bound and conformance checkers as Unclassified. Include normal
provided/associated/via/factory/unit-equivalence positives. Baseline native
setup succeeds and fails at "source witness result lost its origin" (exit134).

### Witness result origin checkpoint

The owned conformance sweep now passes its existing private declaration
origin to method-bound admission. The public checkConformanceMethodBounds
signature remains unchanged and delegates Raw. Only a confirmed false result
comparison emits Source for implementation/factory return mismatch; signature
reads, constraints and all other mismatches retain their original behavior.
There is no new receipt table, repeat comparison, or authority stored on Comp.

Nine existing rejection fixtures retain exact stderr/status/channel in
check/AOT/ORC (27 executions), now Source. Provided/associated results, via Self
results, fallible factories and implicit/explicit unit equivalence pass check
and exact ORC output (eight executions). The new native fixture prints ok:
owned two-entry Source failure versus caller-owned two-entry Unclassified,
then a successful owned Comp whose actual witness link is replaced with the
well-typed unrelated Other.make of a different result. Both public local and
whole-conformance checkers preserve the same mismatch as Unclassified.

The initial internal fixture wrongly asked a successful owned admission to
publish its constraint evidence again. Removed that unsupported setup demand;
owned constructor success remains the healthy control. The mutation refusal
returns before publication and does not claim re-admission is supported.
Independent source/correction review found no remaining scoped issue.
Formal final gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-witness-return-rejection.json).

### Witness factory-kind and parameter-ownership scenarios

Use existing private declaration origin only on confirmed factory-kind
(isFactory / isAnonymousFactory) and argument ownership (inout/move/borrow)
mismatches. Keep calling convention, result, Missing, read/constraint and
publication errors unchanged. No added state, lookup, comparison or loop.

Two existing fixtures cover factory-as-associated-method and default-argument
ownership mismatch in check/AOT/ORC. New native source/raw tests cover each
reason through both owned constructors and both caller-owned analyzers. Healthy
owned state is mutated via the real witness-ID link to a well-typed same-selector
function of wrong kind/mode; both public checkers must preserve the exact reason
as Unclassified. Preserve ordinary default forwarding, factories and inout
witness positives; no successful re-publication of completed evidence required.
Native baseline setup succeeds and fails specifically at
"source witness contract lost its origin" (exit134).

### Witness factory-kind and parameter-ownership checkpoint

Only the two confirmed mismatch branches select Source/Unclassified from the
existing private declaration origin. Calling convention, result mismatch,
Missing, all fallible reads/queries and publication behavior are unchanged.
The comparison order and public checker signatures are unchanged; no new
state, scan, lookup or declaration copy.

Two existing fixtures retain exact stderr/status/channel in check/AOT/ORC
(six executions), now Source. Default forwarding, fallible factories, generic
inout witnesses and via forms pass check and exact ORC output (eight executions).
New WitnessContractFailureDomain native fixture prints ok. Each reason has
owned-two-entry Source and caller-owned-two-entry Unclassified controls, then
healthy owned admission plus a real witness-ID link mutation to Other.value
(non-factory) or Other.act (inout argument). Both public checkers preserve the
exact mismatch as Unclassified. No successful re-publication is requested.
Independent design/source review has no remaining required finding.
Formal final gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-witness-contract-rejection.json).

### Missing conformance witness scenarios

The final !matched branch in method-bound admission is distinct from supertrait
lookup Missing. Header/label/type comparisons exhaust the finite witness list;
requireAdmittedRawRequirement/readRequirementParameter errors propagate via try.
Direct structural equality and grounding/projection normalization have no
numeric cutoff on this path. Projection cycles preserve symbolic terms.
com-pq5j's capped supertrait member searches remain outside this change.

Only the final no-witness diagnostic receives the existing private declaration
origin. Preserve raw public entries and all previous query failures. Scenarios:
five flat reject fixtures across check/AOT/ORC; empty and wrong-signature source
through both owned/caller-owned entries; healthy owned conformance then actual
witness link mutation to wrong selector or same selector/different nominal type
through both public checkers; erased source signature map retains the reader's
original non-Source diagnostic rather than becoming Missing. Positive complete
overloads, default forwarding, via and Chain conformance remain required.
Before implementation, all15 process refusals were Unclassified and native
fixture failed specifically at source missing witness lost its origin.

### Missing conformance witness origin checkpoint

Only final !matched refusal now uses existing private owned declaration origin.
Five fixtures retain exact stderr/status/channel in check/AOT/ORC (15 executions),
now Source. Complete overloads, default forwarding, via forms and Chain
conformance pass check and exact ORC output (eight executions). New native
MissingWitnessFailureDomain prints ok: empty/wrong-nominal signature source
owned-two-entry Source versus caller-owned-two-entry Unclassified; healthy
owned conformance followed by actual witness link changes to a different
selector or same selector/different nominal parameter type; public checker
both entries preserve Missing as Unclassified. Erasing the public source-use
map after restoring the original link preserves the reader's original
selected requirement has no authored signature error as non-Source.

Independent plan/source review confirmed that this direct matcher has no
numeric cutoff and propagates read/recipe errors. The separate capped
supertrait search issue com-pq5j is unchanged. No added scan/state/snapshot.
Formal final gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-missing-witness-rejection.json).

Next investigation pins four source calling-convention mismatches (receiver
readonly/inout in both directions, instance/associated, sync/async) to the
existing sibling refusal. All four check processes currently return the exact
calling-convention diagnostic with Unclassified; they are not repaired by this
checkpoint. [Probe](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-calling-convention-investigation.json).

### Calling-convention mismatch scenarios

Only the confirmed isAssoc/selfInout/selfMove/isAsync mismatch branch receives
existing private declaration origin. Preserve public Raw API signatures, prior
read/query failures, other comparison branches and evidence publication.
Four new flat fixtures pin receiver readonly/inout in both directions, instance
versus associated, and sync versus async: all12 baseline process runs refuse
with the same message but Unclassified. Native baseline reaches the exact
source convention mismatch lost its origin assertion (exit134).

Native controls use File resources with the actual std root for Promise and
exercise each source through owned2/raw2. A separate healthy Text-owned state
with one user conformance has Mutable/inout, Associated/assoc and unique
Moving/move receiver entries. Each actual witness-link mutation is asserted and
restored, and public checker both entries must keep the exact reason as
Unclassified. No successful re-publication is requested. Preserve normal
receiver/associated/async/default/via positives and previous result failures.

### Calling-convention mismatch checkpoint

Only the confirmed calling-convention predicate now selects Source/Unclassified
from existing private declaration origin. Four flat fixtures retain exact
baseline stderr/status/channel in check/AOT/ORC (12 executions), now Source.
Normal async instance dispatch, via/associated forms, inout receiver default
forwarding and generic default forwarding pass check and exact ORC output
(eight executions). Native CallingConventionFailureDomain prints ok.

Its four File+std source cases each exercise owned2 Source/caller-owned2
Unclassified. Separate healthy Text state has one user conformance; its real
witness ID is changed to registered Mutable/inout, Associated/assoc and unique
Moving/move receivers with asserted flags. Both public checkers keep the same
calling-convention refusal as Unclassified; each mutation restores the original
link. No successful re-publication is requested. Independent plan/source review
has no remaining required finding. No new state, scan, lookup or snapshot.
Formal final gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-calling-convention-rejection.json).

### Implementation-bound classification scenarios

The first implementation-bound consumer owns refusal when an implementation
requires a proof not guaranteed by its requirement. Cover successful query
results Missing and semantic Ambiguous, preserving acceptance and exact reasons.
Fresh owned Frontend entries classify Source; public caller-owned entries and
public proof interpretation remain Unclassified, including SourceAdmission demand.
Query Err/Limit must propagate before interpretation; no failure remapping.
The second retained-evidence and publication failures remain unchanged.

Two source fixtures exercise check/AOT/ORC. Native controls cover owned2/raw2,
actual witness-link mutations, public Ambiguous interpretation, and equal, weaker,
inherited and exact-direct-premise positives. Baseline six process outcomes are
Unclassified; native exits134 at `source implementation bound lost its origin`.
Query error preservation is a structural check, not an executed resource-limit
claim; resource/re-entry work remains com-pq5j.

### Implementation-bound checkpoint

The first consumer now classifies Missing and semantic Ambiguous from a
successful query using private declaration origin. Query Err/Limit returns
before interpretation; public interpretation remains fixed Unclassified.
No query, scan, retained state or evidence construction was added.
Six check/AOT/ORC refusals retain exact stderr/status/channel and become Source.
Native source/raw, witness mutation and positive controls print ok; three
existing trait constraint fixtures pass check and exact ORC output (six runs).
Frontend input boundary structural test passes. Independent static review found
no required defect; unrelated indentation was reverted. Its public interpreter
control uses fabricated data, separately from actual query ambiguity controls.
No executed Limit control is claimed. Full gates and com-yeua remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-implementation-bound-rejection.json).

### Direct supertrait proof classification scenarios

Only successful direct supertrait query outcomes Missing/semantic Ambiguous
are classified by existing private declaration origin. Keep the public
prepareConformanceSupertraits entry Raw; both existing private admission callers
forward origin. Preserve normalization, retained-evidence and publication failures
and query Err/Limit. No new state, query, scan or proof selection.

Nine source fixtures (eight existing Missing, one new Ambiguous) refuse with
Unclassified in all27 baseline check/AOT/ORC runs. Native scenarios cover owned2,
caller-owned2 and public prepare/full-check after unsuccessful raw admission,
including a provided callable form; healthy parent/child control retains and
reuses nonempty supertrait evidence. Existing projected/generic/callable-form
positives remain controls. Independent plan review found no required violation.

### Direct supertrait proof checkpoint

Existing public prepare remains Raw; two private admission callers pass the
existing origin to the direct query consumer. Missing and semantic Ambiguous
classify Source for fresh owned admission only. Nine source fixtures retain
exact stderr/status/channel in check/AOT/ORC (27 runs), now Source. Five existing
projected/generic/provided/default/via controls pass check and exact ORC output
(10 runs). Native source/raw/public recheck and saved-parent controls print ok.

Independent review required nonempty parent evidence checks; each clause now
requires a stored row and valid proof ID, with exactly one nonempty clause in
the control. Failed raw admission must publish none. A never-passed extra
control's trait-body syntax was corrected to valid default-argument callable
form syntax; that setup failure is not GREEN. Independent re-review confirms
this reaches callable-form parent preparation and has no remaining finding.
Query Err/Limit preservation is structural, not an executed Limit claim.
Full gates, com-yeua and phase3 remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-supertrait-rejection.json).

### Next producer boundary: overlapping conformances

Source inspection finds two producers of the same diagnostic, not one failure
to wrap at the end: registration (Registration.pw checkConformanceRegistration,
called by registerDeclaredConformance from legacy and Syntax impl lowering) and
post-admission overlap (checkAdmittedConformanceOverlap, called by
Frontend.admitFrontendNominalDependencies). The latter already has a private
origin-aware caller; registration needs origin forwarded through the actual
Syntax top-item/published-item/impl private path. Public raw lowering and
registration APIs must remain Raw, including the legacy AST path. Do not infer
source origin from public SourceTypeUses, selected IDs or the shared message.

Before changing code, establish which producer the six remaining overlap
fixtures reach; cover registration and normalized projected overlap separately,
public/raw controls and a disjoint positive. Preserve structuralOverlap
AnalysisLimit as Limit via its existing try, not as source overlap. No change
to acceptance or new proof/scan is intended. This is a restart investigation
record, not an approved implementation or completed test.

### Overlap classification scenarios

Isolated diagnostic tracing of the six current refusals identifies registration
for extension_conformance_generic_overlap / extension_duplicate_conformance,
and post-admission for conformance_dependent_receiver_overlap,
conformance_receiver_projected_overlap, conformance_target_projection_overlap
and impl_receiver_projection_overlap. All18 baseline check/AOT/ORC runs are
Unclassified with complete terminal reports and the expected overlap reason.

Forward existing origin through private Syntax top-item/published/impl and
registration paths; all public entries and legacy lowering remain Raw. Apply
origin only at the three overlap refusal returns, not normalization or Limit.
Native scenarios: fresh owned2 versus caller-owned2 for direct/pub/extension,
projected target and receiver; public registration and Syntax top/published/impl
rechecks on actual IDs; legacy AST lowering on parsed source; explicit raw
duplicate arena followed by public admitted checker; disjoint namespaces and
distinct trait arguments remain valid. Producer trace is diagnostic evidence,
not a semantic candidate. Normal source/native controls and independent review
are required before recognizing this checkpoint.

### Conformance overlap checkpoint

Private origin now reaches both producers through Syntax lowering and nominal
admission. Public APIs and legacy lowering retain Raw; no origin state, scan
or query was added. Three overlap returns use the private diagnostic producer.
The six fixtures keep exact stderr/status/channel in 18 check/AOT/ORC runs and
become Source. Six existing disjoint/projected/extension/provided controls pass
check and exact ORC output (12 runs). Native owned/raw, public registration,
public Syntax/legacy lowering and post-admission raw injection controls print ok.

New native setups were corrected before GREEN: public lowering is tested at
its pre-admission phase, separately from owned canonical registration; manual
Comp constructions reserve TypeRef sentinel before lowering. Setup failures
were not counted as RED/GREEN; the original Source-domain RED assertion is
unchanged. Independent review confirms matching stages, source identities and
restoration contracts, with no remaining required finding. Structural overlap
AnalysisLimit preservation is checked structurally, not an executed Limit claim.
Full gates, com-yeua and phase3 remain open.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-conformance-overlap-rejection.json).

### Next ownership producer inspection

The eight finite use-after-move refusals share Verify/Expr.pw's Ident branch:
recordIdentBinding establishes the local and verifyIsMoved reads mutable
cur.verifyMovedIdx before constructing an Unclassified diagnostic. A source
expression marker alone is insufficient authority for this state-dependent
refusal: public raw verifier callers can supply or alter ownership state.
Trace the owning verification entry and its moved-state production before
choosing a private origin/capability boundary. Preserve checked dead-code and
branch-merge behavior; do not alter ownership acceptance merely to classify
failures. No ownership classification implementation is claimed here.

### Ownership refusal transport plan

The 8 current use-after-move fixtures produce 23 Unclassified refusals and one
unused ORC success across24 baseline executions. A private lexical preparation
helper is not source authority: public raw prepareLexicalBody reaches it.
The existing CompilerSession does own private Comp, but forwarding a detached
public token into Frontend would permit owner/input substitution.

Use a closed structured CompileDiagnostic sum: ordinary rendered Report versus
a dedicated semantic refusal. No parallel message/cause authorities. The owning
request consumer generates Source from its own typed result; raw APIs merely
render the semantic refusal Unclassified. Keep its canonical cache variant, not
a flattened Raw Report. No diagnostic-text classification or global source flag.
Independent source investigation and plan review supports this arrangement;
reorganizing CompilerSession/Backend modules is unnecessary.

First isolate a behavior-preserving Report/accessor migration. Existing
DiagnosticValues, FailureDomains and DiagnosticNotes are GREEN baselines. Preserve
all constructor labels/defaults, severity/domain/location/message/notes and
terminal failure transport. Internal test field reads migrate to accessors, not
new expectations. Then add the ownership semantic variant and owned consumer
projection with Source/Raw, corrupt cursor, cache re-request, generic, lazy,
branch/dead-code and positive controls. Both stages require independent review.

### Diagnostic scratch input integrity correction

During the Report migration, self-compilation rejected an unchanged constructor.
The cause was the diagnostic build's delta-only copy: abandoned prototype
changes survived in SourceTypeAdmissions.pw (extra required member) and Mid/Ir.pw
(old sourceCallConflicts API), because these product files had reverted to the
comparison revision and were no longer copied. The rejection also reproduced
without the Report sum; it was not evidence against the new representation.

Replace that scratch copy with a complete source sync and per-file hash equality
assertion before compiling. Prior observations remain recorded but candidates
from this scratch after the prototype edits are not certified exact product
revisions. Revalidate affected native/control scopes on the complete product
source and reconcile the final full gates before task completion. Formal
self-host records used distinct frozen worktrees and are outside this scratch
correction. The Report migration remains WIP until fresh complete-input gates.

### Structured Report migration checkpoint

The Report/accessor migration builds from complete product src (every source
file hash matches), with std contents also matched. Existing DiagnosticValues,
FailureDomains and DiagnosticNotes retain exact status/stdout/stderr. The real
private terminal producer passes25 controls. DiagnosticNotes passes LLVM22
ASan/LSan with explicitly instrumented IR. A temporary runner executes the
latest implementation-bound, supertrait and overlap native fixtures against
this complete source and prints three ok lines; only their entry names change
for import. These three boundary scopes are freshly revalidated.

Independent source review confirms all client changes are five-accessor syntax
substitutions except four constructor order adjustments; unchanged expectations,
constructor defaults, Note fields and leaf DAG. No substitutions occurred inside
string literals. Source authority/ownership acceptance is unchanged in this
first step. Dedicated ownership variant and owned interpretation remain next.
Full gates and performance remain open; previous mixed-scratch observations
are not silently promoted to product revision certification.

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-diagnostic-report-values.json).

### Report fixed point and performance follow-up

Standard run20261118T224254-self-host-cdd742 uses verified development carrier
37fefb30 and reaches generation2 equality of LLVM, runtime and successor bytes
(e2360a6d). The input is unchanged. The run nevertheless fails after the third
LLVM output is empty while the compiler exits0; com-x386 retains this existing
output-status observation. Two successful times8.392522/8.330378 are not a
formal median. An older seed carrier c367 first rejected a current type check,
so its failed attempt supplies no timing.

A no-storage alternating diagnostic on the same current source and explicit
current std emits one LLVM hash in all6 outputs. Earlier37fefb30 compiler median
is7.376004; newe2360a6d median7.602993. This proves a difference between those
compilers, not sole attribution to Report (the older compiler predates other
changes). Before adding ownership semantic refusal, build the immediately
pre-Report55b70b6e complete-source optimized baseline and isolate the difference.
The7-second goal remains unmet, not judged difficult/impossible.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-diagnostic-report-self-host.json).

### Performance source review and next comparison

Independent performance review distinguishes facts from hypotheses. Plew's
current enum layout adds a tag word even for one variant (GenericStruct.pw /
Enums.pw); if Err dominates the payload, Result[T,CompileDiagnostic] also grows
one word on success paths. Return ABI stays UnchangedValue. A nonconsuming
Report payload bind produces EnumPayloadCopy and potential whole-report ARC,
but its successful-compile execution frequency and optimized cost are unmeasured.
Defaults already existed in the old struct, so their mere existence is not a
new cost. No sole cause or optimization is adopted from these observations.

The next comparison uses55b70b6e versus180d4c3f, complete fresh source trees,
the same carrier/LLVM/pipeline and one fixed compile input. Record wall/user/sys,
RSS, sizes and LLVM/runtime equality. Separate compiler-runtime difference from
processing a larger source. Examine hot Result return/try/Ok machine code first
if the difference persists, then count getter/factory executions; do not distort
the API or weaken source authority based on speculation. Fresh snapshot file
sets, not delta copies, are required for this comparison.

### Exact Report performance comparison

Fresh Git-archive55b70b6e baseline, identical37fefb30 carrier and LLVM20
pipeline, succeeds with complete input hashes unchanged. Five alternating pairs
on the same current source give7.461869 versus7.664992 seconds; all10 emitted
LLVM hashes and both generated runtimes agree. This isolates a roughly0.20-second
compiler-runtime difference from processing a different source. It is diagnostic
comparison evidence, not a completed formal self-host median.

Independent optimized-IR and final-arm64 review finds some widened Result
returns, but the large `check` IR expansion becomes fewer final instructions
and zero stores. `buildMidCallEvaluation` grows in frame/code size. These static
counts do not quantify dynamic causes; getter ARC is not established as the
primary cause. The report abstraction and authority boundaries remain required.

A fresh isolated diagnostic source changes only buildEnumFromValues initialization
from full zero to explicit LLVM undef. This tests inactive-payload costs; it is
not an adopted product change. Before adoption, audit tag/active-field initialization,
all match/ownership/repack/ABI consumers and zero-sentinel/byte-observation
dependencies; retain semantic controls, ownership sanitizer coverage and
same-input measurement. No verifier or failure classification is weakened.
[Exact evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-diagnostic-report-exact-performance.json).

The isolated inactive-padding diagnostic reached a second optimized compiler
(5770fa52), so its own code reflects the proposed lowering. Alternating5-pair
comparison gives7.711814(product) versus7.640997(diagnostic), roughly0.9%.
Eight existing native enum/Result/try controls and two explicit LLVM22
ASan/LSan controls pass exact expected output. The LLVM output hashes differ
as expected from zero versus undef padding; this is not fixed-point evidence.
The product source remains unchanged and the optimization is not adopted.
Independent consumer review found typed variant-selected ARC/match/repack,
but full active-field count/types/order must be established or enforced before
adoption, including malformed raw Mid controls. The small improvement alone
does not recover the7-second goal. Remaining repeated-work costs still require
measurement; recovery is not judged difficult. Exact record above includes
both generations, the setup-recording error and all control results.

### Performance diagnostic disposition and next bounded probe

The inactive-padding experiment is not adopted. Its raw-Mid safety inquiry
confirmed the independently reviewed enum construction gap com-d607, assigned
to phase-four Mid/LLVM admission without adding a phase-three prerequisite.
Reordered elements are a valid field-index mapping control, not an error. This
small optional optimization does not justify expanding this diagnostic task.

Existing phase traces record7183 lexical function verification events with7183
distinct function indices. Whole-function duplicate verification is not established.
The finite resolveTy performance increment is adopted: use the existing pooled
immutable head instead of acquiring owning TypeRef child arrays, retaining the
same semantic decisions. Latest-source alternating5-pair medians are7.654653
versus7.582012 seconds; all10 LLVM outputs equal each other and the prototype's
initial self-compile output. This is not a formal standard-run median or
successor-binary fixed-point claim. Source/std files exactly match the validated
cd16d25a candidate. Direct native before/after, existing native receiver/generic/
projection controls, two rejection inputs in check/AOT/ORC, legacy zero-nameId
and retained-view-base assertions pass. Independent adoption review finds no
must-fix. Manual TypeHeadResolution documents the direct regression controls.
[Reader evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-pooled-type-head-reader.json).

The adjacent finite reader cleanup also consumes existing canonical head/child
readers in tyRefIsGround, acquires immutable childCount once, and obtains only
nameStart/nameLen inside callableParameterTypeMatchRank's numeric branch.
Complete semantic children, projection failures and rank decisions are unchanged.
Fourteen scoped controls plus actual registered-path native checks pass, and
all10 LLVM outputs on the final source agree with each other and the initial
prototype output. Independent review approves structural adoption. Latest medians
are7.540963 ->7.548907 seconds: no wall-time improvement is demonstrated.
The static TypeRef retain/drop calls disappear from both queried functions,
but this is not dynamic performance or final gate evidence.
[Reader cleanup evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-pooled-grounding-ranking-readers.json).

The7-second objective remains unmet, not judged difficult. Stop speculative
leaf-reader edits as a performance strategy: next isolate remaining aggregate
getter result-copy costs with a minimal program and actual optimized IR before
choosing a broader change. Do not assume the existing argument-forwarding
optimization covers returned temporary projection. Ownership semantic refusal
and this task's final producer-to-consumer/gate work remain unfinished.

### Normal-suite reconciliation after pooled readers

Candidate c6f5542b (product5ff6defd) completed the standard normal suite
20261119T014141-test-d92083 with unchanged inputs and exit1. The harness has399
failures:368classification,16internal run refusals,12internal run aborts,
2structural gates and1diagnostic mismatch. Supervisor397failure events are
a different count. The finite list and comparison limitations are retained in
[normal evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-pooled-readers-normal-suite.json).
Do not infer producer causes from consumer classification labels or attribute
different-source signature changes to the pooled reader edits.

The newly observed SourceCompletionDiagnostics refusal was a missed internal
Report accessor migration. Four reads now use the existing severity/message
accessors; assertions and golden output are unchanged. Fixed-candidate original
check refusal and repaired actual ORC exit0/exact output are retained in
[accessor evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-completion-diagnostic-accessors.json).
Independent neutral review found no must-fix; source/evidence review only, not an
independent execution. Untraced watchdog interruption and an unsupported CLI
flag ordering are not GREEN. AOT and full normal remain uncertified. Other new
signatures and the semantic ownership variant remain open.

The two new structural gate failures were stale probes for the former raw access
helper and pre-forwarding method condition. They now require the source-owning
helper after ownership and before publication, its common access analysis and
source provenance interpretation, and the selected synchronous/async-forwarding
method admission. Both scripts pass, including existing provided-method ORC
output. Four isolated mutations remove required ownership/access/provenance or
async admission checks and are rejected. The ownership mutation removes a call;
order is separately checked by source-position assertions. Independent review
has no must-fix. [Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-structural-test-reconciliation.json).
No product repair, full-suite pass or phase-three closure follows from these
internal compatibility corrections.

### Declaration access scalar consumer

CPU sampling of c6f5542b mapped callTemplateAt to current body identity. The
declaration request only needs mayHaveStorageArguments, already exposed by
the same owner-aware operation head reader. checkBody now consumes that
scalar projection; owner/session/site checks, conservative defaults, required
ownership and conditional access verification remain unchanged. No new store,
authority or compiler-specific ARC exception.

An exact archived prototype built with carrier37/common LLVM20 pipeline. The
same-source alternating5pairs have medians7.646253/7.621242seconds and all10LLVM
identical; one8.176s after sample is retained. Treat25ms as a small observation,
not certified recovery. Existing head/storage-publication controls emit equal
LLVM in4compiles; unchanged baseline native golden successes are explicitly
reused, not relabeled new execution. Independent review has no required concern
and accepts the structural cleanup. [Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-declaration-access-head-reader.json).
Formal fixed point,7seconds and task/phase-three closure remain unachieved.

### Compact immutable diagnostic presentation storage

The Report case retains its public DiagnosticReport payload type. That type
privately owns one immutable report in Array value storage; its factory alone
establishes cardinality. Accessors derive the same severity/domain/location/
message/notes. No public Ref, weak identity, nonsendable field, source authority
or parallel presentation/cause store is introduced. The existing private
presentation contract is explicit in diagnostics.md.

The exact archived prototype has matched5-pair medians7.552111/6.975506seconds
on identical fc67841d source, all10LLVM equal. This is diagnostic timing, not an
official fixed point or7-second completion. Creation adds one allocation per
report to reduce the success-dominant Result inline failure width.

Validation includes8before/after-library x old/new-compiler native andLLVM22
ASan/LSan controls; heap-backed message/location/notes escape the report, copied
reports survive owner destruction, Result dictionary removal preserves failure,
notes retain CoW, and any-sendable erasure remains available. Constant-only
String escape tests were strengthened before acceptance. The registered normal
fixture DiagnosticValueLifetime has4native/ASan runs with exact stdout/empty
stderr and equal old/new LLVM. Three unchanged diagnostic rendering goldens and
the actual ProducerFailureDomains native source-cache retry/drain/raw-domain
probe pass. External weak/storage access is rejected in8contrasts.48ownership
CLI outcomes and8domain/input cases preserve primary diagnostics, status and
channel. Both compilers retain7auxiliary ORC missing-module/context errors; this
is not a repair or certification of that existing terminal-refusal path.

Independent adoption review found no required issue. The independently adopted
declaration head reader is not in this prototype binary; the combined frozen
source requires formal/affected final gates. Main, seed and adopted carrier are
unchanged. [Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-diagnostic-value-storage.json).

The semantic ownership refusal remains next. Preserve compact transport when
adding its canonical owned context; do not reintroduce a large inline alternative
or a duplicate mutable Report merely to carry Source classification. This is a
representation constraint on the already-planned variant, not new task scope.

Sanitizer evidence correction: the first hand-run sanitizer controls omitted
compiler --asan and only checked generic __asan_ presence; those labels were
withdrawn (native results remain valid). Re-generated with --asan, then LLVM22
ASan and sanitizer link/LSan. Four storage controls each contain286actual memory
check calls (267/268inside plew.body.*); the registered two contain271(253inside
plew.body.*). All six sanitizer executions pass. Current evidence records flags,
call counts and the invalidated attempt. Independent review of actual raw and
instrumented LLVM confirms genuine function-body instrumentation, not merely
global/module registration. Full compiler/corpus ASan remains unclaimed.

### Combined formal self-host checkpoint

Standard self-host20261119T035845-self-host-8760ac on95bf9d60 passes with
unchanged inputs. Generation2LLVM/runtime and successor binary match; all three
measured LLVM/runtime hashes agree. Times7.698432/7.067001/7.069988seconds, median
7.069988. The first slow sample is retained. The7-second goal remains unmet,
not judged difficult to recover. This validates the combined diagnostic storage
and declaration head-reader fixed point, not full functional gates or closure.
[Formal evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-compact-diagnostic-formal-self-host.json).


### Semantic use-after-move transport increment

The verifier now returns a compact dedicated cause with session, authored owner,
resolved declaration binding, expression and owned location. Raw caches retain
this variant. Internal session dependencies use private raw cores; public exits
interpret only their own result after session/expression/owner comparison.
General reports are unchanged. Fresh eager/request constructors also interpret
failures before their Comp escapes. No moved-state analysis is repeated.

The baseline eight inputs plus reached/unused generic controls have30old/new
comparisons:28Unclassified refusals becomeSource with identical primary errors,
status and auxiliary ORC messages; two unused lazy cases remain successes.
This first CLI candidate predates the eager-open review correction. The current
source manual native test passes forged cursor, real different owner, foreign
session, invalid expression, raw cache/drain, owned retry, whole and eager cases.
New semantic lifetime and existing report lifetime controls pass native and
proper LLVM22ASan/LSan, including actual Plew body memory checks.

Independent review found and then verified the eager-open correction; no remaining
source must-fix. Final candidate reconciliation, generated layout/performance
and full gates are still pending. This task is not complete.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-ownership-semantic-refusal.json).

The initial semantic candidate regresses the identical-source official-inner
comparison7.189309→7.319353seconds (all10LLVM equal). Investigate aggregate
Result/diagnostic representation and ARC dispatch before final adoption. Do not
weaken source authority or mislabel this as within the7-second objective.

The internal SourceClosurePublication abort was a stale raw-navigation
expectation: saved owner/expression plus foreign bodyKey was expected to succeed.
The fixture now checks InvalidBlock for that inconsistent identity, then checks
valid minimal navigation consumes prepared metadata and the canonical body's
sourceFunction equals saved.bodyKey. Native RED/GREEN, original golden and
independent contract review are retained. No product admission rule was weakened.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-closure-navigation-fixture.json).

### Opaque cause transport

CompileDiagnostic now owns private fixed-cardinality Array storage of one
closed DiagnosticData sum. Ordinary factory labels/defaults are unchanged;
branch-internal enum observations migrate to the dedicated named factory and
typed optional accessor. The sole cause remains canonical in caches; private
source-owned interpretation is unchanged. Context observation allocates no
extra Array and introduces no reference identity.

Latest72c7f39b baseline/prototype same-source5pairs give7.275936/7.239295seconds,
all10LLVM equal. Representative raw Result[U64, CompileDiagnostic] shrinks24to16
bytes. Treat36ms as a small observation, not demonstrated7-second recovery or
proof that ARC alone caused the prior regression.28Source refusals/two unused
lazy successes and auxiliary ORC messages are identical in60CLI controls.
Manual owner/cache native,6privacy refusals, and native/LLVM22ASan/LSan for
semantic and ordinary report lifetime pass. Fresh candidate emits byte-equal
LLVM/runtime for those executed lifetime controls; execution reuse is explicit.
Independent source/design reviews have no must-fix. Formal/full gates remain.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-diagnostic-cause-value-handle.json).

The remaining new FunctionCompletionTypeIdentity refusal called the removed
viaSignatureMatches helper. All original type/grounding/overload assertions stay;
the final detached comparisons now exercise four actual selected delegation
programs, with exact distinct refusal reasons and both positive contracts.
Fixed-candidate RED, full native GREEN and neutral review pass. The strengthened
divergence case rejects at body checking before the delegation comparison; no
claim is made that it isolates that private branch.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-completion-identity-fixture.json).

## Public surface classification checkpoint

The private surface core retains Exposure separately from existing inference
diagnostics. Only fresh admission interprets Exposure as Source; public raw
rechecks remain Unclassified. [Finite evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-public-surface-refusal.json)
records 42 RED/GREEN CLI pairs, ten positive checks, native authority/retry
controls, and four reached inference-fault controls preserving Internal/location/notes.
Independent source/evidence review found no must-fix. This does not close this
ticket, the full normal suite, or the 7-second performance gate.

## Missing field classification checkpoint

The structural absence check runs once, keeping its existing shortcuts/order.
The public arbitrary-message wrapper remains an Unclassified report. Private
source callers retain a typed MissingField cause, and private owned consumers
check the recorded receiver owner plus exact Field/Arrow operation before Source
interpretation; failed parent expressions need no fabricated successful fact.
[Finite evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-missing-field-refusal.json)
records 20 unchanged CLI refusals now Source, one unused ORC success preserved,
30 before/after positive mode controls including Unit fields, raw-cache/owner
native assertions, and cause lifetime native/LLVM22 ASan/LSan. Fresh candidate
LLVM/runtime identity makes execution reuse explicit. Independent source/evidence review found no must-fix and permits finite adoption.
Whole-task gates remain required; construction/pattern failures are separate.

## Frozen normal suite reconciliation

The full standard test `20261119T074607-test-0a8555` (source3c03a209,
candidate b9fe38ed) ended1 with unchanged inputs, skip0 and366failures versus
399 on the previous pooled-reader run. Case events remove29classification
failures and three internal-run failures; both old raw structural failures
are gone. One new raw structural failure is frontend-input-boundary's
order-dependent text slice. [Full evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-missing-field-normal-suite.json).

The internal boundary gate was repaired to extract balanced declarations instead
of using the next method as a delimiter. It retains the forbidden static
operations, current private Raw preparation before LLVM and owned public
interpretation, and checks raw/owned public wrappers. Current source passes;
seven boundary counterfactuals fail and two scope/brace noninterference controls
pass. Neutral review finds no weakened guarantee. [Test evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-frontend-boundary-test.json).
This does not rewrite the frozen failed run or close the339remaining
classification cases,25run failures or one diagnostic mismatch.

## Assignment write-capability increment

Cover the five existing verifyAssign mutability refusals (element, field place, binding, read-only Ref, immutable pointee field). Exclude undeclared names, weak dereference, visibility, literal/type and inout errors. Existing nine fixtures reproduce 27 fixed-candidate Unclassified refusals across check/AOT/ORC; preserve exact message/location/status and change only owned classification.

A typed cause retains session, recorded target owner, assignment statement and target, kind and owned location. Statement dispatch supplies the authored operation; public direct verifyAssign keeps ordinary raw-report behavior. Existing mutability decisions run once. Raw request cache/retry/drain retains the cause; only private owned consumers interpret matching retained target and assignment operation. No repeated mutability resolution, fabricated facts or catch-all Source promotion. Cover foreign/unknown/out-of-range/wrong operation, raw cache/retry/drain, own lazy/whole/eager consumers, ordinary Internal noninterference and positive writes. Independent review and fresh candidate validation are required before adoption.

### Assignment finite checkpoint

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-assignment-refusal.json): four kinds (binding, field place, Ref write, pointee field) cover27 before/after refusals across9 inputs and3 modes; only domain changes to Source. Five positive inputs × old/new ×3 modes preserve30 successful executions and ORC goldens. Fresh candidate6bba1c3e from standard build20261119T092911-build-cfffed has unchanged inputs/exit0. Raw retries/drain, direct public raw call, wrong kind/nonassignment/range/owner, private helpers and owned lazy/whole/eager controls pass. Same-text injected Internal retains location/notes in owned paths. Cause lifetime native and LLVM22ASan/LSan pass with212 actual body memory checks.

Review found two helpers incorrectly public; both are now private with external rejection controls. Independent re-review permits this finite adoption. **Element remains unproved for owned Source:** existing index_immutable source is rejected earlier by its inout requirement, unchanged in all3 old/new modes. The Element condition is retained and connected to the typed cause but is not credited as an executed owned path. This checkpoint does not close the five-kind increment, this ticket, full suite or performance gate.

## Next finite producer: unique place copy

After the active fixed-input self-host ends, reproduce the seven existing unique-copy fixtures across check/AOT/ORC. Preserve checkUniquePlaceCopy's inoutOk/place/typeOf/kind/unique decision order and evaluate each once; existing typeOf failures propagate untouched. Retain a dedicated UniqueCopy semantic cause with session, saved expression owner, expression and owned location. Raw public calls remain Unclassified even when returning that cause. Only existing private owned consumers may interpret their own result after saved-owner observation; missing provenance stays raw, never repaired by fabricating facts.

Cover newtype, enum, field, local/reassignment, bare argument and namespace paths; raw cache/retry/drain, foreign/unknown/range owner, inout bypass, nonunique and fresh/move successes, same-text Internal noninterference and cause lifetime. Plan review ownership_failure_origin_review found no needed specification decision or new analysis. Direct verifyAssign's existing Report guarantee is only for its assignment-capability refusals; a downstream unique-copy refusal may legitimately be a raw semantic cause. No source edit or test execution while formal self-host is active.

### Unique-copy finite checkpoint

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-unique-copy-refusal.json) retains21 before/after refusals on7 fixtures×3modes; only Unclassified→Source changes. Normal nonunique/fresh unique/move/enum/newtype controls preserve30 old/new executions and ORC goldens. Native raw direct cause/inout bypass, cache/retry/drain, owner boundaries and owned lazy/whole/eager pass. A same-text Internal fault at the existing typeOf try propagates with exact location/notes. Fresh lifetime native and LLVM22ASan/LSan pass with217 actual memory checks; runtime matches the executed controls exactly.

Standard build20261119T095937-build-41f8d8 passed unchanged inputs. Independent final review found no must-fix and permits this single-producer adoption. Existing decision order and typeOf Err propagation remain unchanged; raw semantic causes do not acquire Source authority. The full ticket, normal suite and absolute7-second gate remain open.

## Normal-suite refresh after ThinLTO integration

[Fixed candidatefc2fba44 normal suite](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-thinlto-normal-suite.json), standard20261119T170630-test-19b10a, exits1 with unchanged inputs and skip0. Failures366→349:323 classification, existing run25, diagnostic1. No new failing label;16 assignment/unique-copy classifications and the internal input-boundary checker disappear. This is failed-suite evidence, not closure. Formal WIP median6.929691s recovered independently; final G1/G2b remain open.

[Preserved323 diagnostic survey](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-post-thinlto-unclassified-survey.json) groups current stderr without rerunning or inferring domains from text. The next finite candidate is the six visible-free-function ambiguity refusals in findFunc; the seven static trait-member ambiguity refusals are a separate producer. Inspect source ownership and existing selection-result transport before choosing a typed cause. Do not broaden Source to unrelated errors returned by ranking or checkOverloadAmbiguity. Success ranking/selection must remain single-pass, and raw helper use must retain its non-Source interpretation.

## Visible free-function ambiguity scenarios
Use a private closed selection result for the existing findFunc decision. Public U64/sentinel findFunc stays a raw compatibility projection; resolvedCallee connects only AmbiguousVisibleDeclarations to a dedicated failure cause. Keep source expression identity out of selection. Preserve errors from ranking/checkOverloadAmbiguity and gen fallback unchanged. Negative provenance is failure-only, captures the actual arguments and Function/Global/Closure owner from the existing source recording context, and is distinct from existing missing/no-candidate evidence. No successful parent call fact is fabricated.

Before implementation, run the six current fixtures in check/AOT/ORC with the formalfc2fba44 candidate: expected Source, existing Unclassified is RED. Then cover raw findFunc/resolvedCallee, cache retry/drain; foreign/unknown/wrong owner/session, malformed range/operation/name/arguments and synthetic exclusions; private owned lazy/whole/eager; same-text Internal and upstream error propagation; single/first-label/no-candidate/closure-shadow/gen successes; separate static ambiguity noninterference; private helper access and native/LLVM22 sanitizer lifetime. Source success path must not copy arguments or rerank. Independent plan review free_function_ambiguity_origin_review accepts this endpoint without a specification decision, emphasizing missing and ambiguous negative results must remain distinct.

### Visible ambiguity implementation checkpoint (not closure)
Eighteen fixedfc2f check/AOT/ORC cases show the intended message/status with Unclassified (RED). Initial fresh prototype passes all18 with stdout/stderr byte-identical. Private closed selection preserves raw findFunc Report/sentinel API and unrelated Err propagation; resolvedCallee alone creates the dedicated opaque cause.

Native raw-owner control exposed cursor-only proof overwrite (panic with the exact named assertion). The private active-owner equality guard resolves it without activate or successful fact publication. A zero-argument imported call then exposed expression ID0 being incorrectly treated as invalid in the new observer; Expr0 is valid and now uses range+retained-input checks. Native owner/range/name/argument/duplicate-operation controls, raw retry/drain and owned lazy/whole/eager, plus zeroarg/Closure/Global are GREEN on source. Lifetime is native and LLVM22ASan/LSan GREEN with241 actual body memory check calls. Additional setup failures in newly created probes were not counted as product RED.

Final frozen source build20261119T184244-build-71f3d4 is running; no final source adoption or task completion is claimed. Remaining: final candidate CLI/noninterference/positive controls, private boundary/fault propagation, final independent review and matching-source performance observation. Earlier build snapshots omit later safety/index fixes.

Follow-up within this ticket: existing general sourceExpressionHasOwner still rejects Expr0. New observer does not inherit that invalid sentinel assumption; characterize direct receiver0 missing-field/use-after-move callers before this ticket closes. This is not yet a proved source-case failure. The extra zeroarg raw probe uses FrontendInput.File; a relative-path Text+imports setup initially failed earlier with NoMatching and is not an ambiguity-path proof. SourceAccess path preconditions should be consulted before calling that a product defect.

Independent plan/guard review accepts this finite private-owner endpoint. The hypothetical raw operation that separately changes the active source owner and then submits another body's AST remains unproved as a Source leak: private owned consumers accept neither external Comp nor supplied diagnostic. No lexical-owner claim beyond the retained query event is certified here.

### Visible free-function ambiguity finite adoption

The source increment52c56447 is accepted after final build20261119T184244-build-71f3d4 (unchanged inputs, exit0) and independent reconciliation. [Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/phase3-free-call-ambiguity-refusal.json) retains final21 source refusals (six existing inputs plus Expr0/zeroarg) over check/AOT/ORC, full stdout/stderr equality to fixedfc2f except private domain. No extra selection/argument-copy on successful lookups. The public raw findFunc U64/sentinel/Report contract remains; only dedicated private owned cause interpretation changes classification.

Native controls cover raw adapter, explicit rank1 first-label fallback/no candidate, cache/retry/drain, session/owner/name/range/argument/operation exclusions, unchanged prior proof under raw cursor mismatch, private active-flag mismatch/no-active fault, Function/Expr0/Closure/Global and explicit gen-only namespace fallback. Actual rank/checkOverload helper fault snapshots retain same-text Internal with original location/notes across raw retries, private owned and eager paths. Snapshot-only hooks are not production APIs. Fresh final-candidate lifetime native/LLVM22ASanLSan passes with241 actual memory checks.

Additional controls: static trait ambiguity21 old/new comparisons preserve classification, including unrequested lazy success; two private methods are rejected externally. Positive24 old/new mode executions and4 identical LLVM outputs, plus deriveHash gen/native goldens and equal generated source. Positive compiler stderr contains provider std paths and is not claimed byte-identical.

Matching-source alternating5-pair observation: old6.777299s / new6.748447s median; all10LLVM equal, all new samples below7. Operational formal-text versus native development ThinLTO carriers are compared, so this is neither a frontend-only isolated attribution nor a new formal G2a. Independent review free_function_ambiguity_origin_review finds no source must-fix; final test inputs and receipts are fixed separately.

This adopts one producer only. com-yeua, normal-suite refresh and phase3 remain open; latest whole normal suite349fail is not rewritten into a passing result. Next characterize existing general Expr0 owner observation, then the separate static trait ambiguity producer. Main/seed/adopted carrier remain unchanged.

## General expression-owner zero boundary scenarios

Characterize the existing sourceExpressionHasOwner zero filter using missing-field on an empty constructed receiver and on a parameter receiver. Both have a valid first AST expression; TypeRef0 sentinel rules do not determine Expr index validity. Before production edits, preserve six check/AOT/ORC statuses/domains/messages and verify the actual MissingFieldRefusal receiver and retained owner.

Endpoint: owner observation accepts any in-range expression with a retained matching source owner, including0; it still rejects unknown/unrecorded input, foreign session/owner and out-of-range identities. Do not create facts or broaden raw Source interpretation. Re-run relevant existing missing-field/assignment/unique-copy/ownership probes and private owned controls, plus native/sanitizer lifetime if payload/lifetime changes. No language acceptance, cause payload, ARC policy or parent-fact fabrication is authorized. Independent review before finite adoption.
## General expression-owner zero boundary outcome

The native RED confirms a real MissingFieldRefusal receiver0, then fails owner/operation observation. Six CLI mode controls reproduce Unclassified; removing only the invalid zero exclusion makes all six Source with byte-identical stdout/stderr and exit1. The common observer still requires session, arena range and recorded canonical owner, and does not create facts or grant raw Source authority.

Standard isolated build 20261119T194348-build-28aac5 exits0 with immutable inputs unchanged. Fresh native ExpressionZero/MissingField/Assignment/UniqueCopy/Ownership probes all pass their exact goldens with empty stderr. New direct controls reject empty arena0, admitted-but-unrecorded0 and failed-parent provenance, alongside wrong/unknown owner, foreign session, range and forged-operation controls. Independent expression_zero_owner_review accepts this finite increment with no must-fix. Payload, lifetime, ARC and code generation are unchanged; existing sanitizer evidence is retained. No new formal performance result is claimed.

Evidence: meta evidence/rejection-domains/diagnostic-domain-implementation/phase3-expression-zero-owner.json. com-yeua remains open; next separate producer is static trait ambiguity. All execution handles collected. Main, seed and adopted carrier remain unchanged.
## Static trait member ambiguity transport scenarios

Finite next producer: the seven generic/projected/provided trait member ambiguity fixtures diagnosed at Codegen/Check/Bounds.pw staticMemberResolutionWithOrigin's second rank2 result. Keep existential requirement ambiguity and extension-source ambiguity separate. Freeze check/AOT/ORC status, exact output and classification first, including lazy unrequested success. Preserve candidate discovery/ranking, source-view preference, existing rank failures and missing/mismatch results; do not rerun resolution to classify.

Retain a dedicated semantic refusal only for the actual ambiguity outcome. Raw public staticMemberResolution remains Unclassified; only private owned consumers may interpret their own request result using retained authored operation and active canonical owner. Negative controls include empty origin, wrong operation/name/args/receiver, unknown/foreign owner/session, cursor-only spoof, modified arguments and same-text Internal propagation. Successful static selection/ordinary concrete methods and free-call ambiguities must remain unchanged. Cache/retry/drain and owned lazy/whole/eager complete the boundary. No spec or dispatch policy change is authorized.
## Static trait member ambiguity finite outcome

One negative result at the second rank2 branch is retained without reranking. Authored Method/ExtMethod, active canonical owner and exact receiver/type/view/arguments are recorded only on failure; raw empty-origin calls preserve the original Report and cannot replace retained proof. Private owned consumers interpret only their own result. Other ranking and selection paths are unchanged.

Fresh isolated build20261119T195805-build-0c8aa2 passed with immutable inputs unchanged. Final eight inputs x3modes:17 refusals became Source with byte-identical status/stdout/stderr,7 unused-body ORC successes remain. Invoked.pw additionally proves actual ORC callback failure classification. Native final probe covers both Method and parameterized ExtMethod, raw/cache/drain, owned whole/eager, wrong session/owner/type/range/name/operation/receiver/view, same-count changed view arg, every Arg field and same-spelling unrecorded expression. Snapshot-only active/cursor hooks cannot replace/create proof without matching private active owner. Actual rank helper same-text Internal keeps domain/location/note through raw retries and owned/eager consumers. Lifetime native and LLVM22ASanLSan248 actual-body checks pass; production exposes no fault hooks.

Positive42 mode checks have7 identical old/new LLVM pairs; free-call21 mode controls preserve existing Source outputs. Independent static_ambiguity_transport_review reran native probes and verified mode/performance receipts; finite adoption approved after the demanded ORC/nonempty view controls. Matching-source alternating5pairs:6.877379 to6.900649 median, all10LLVM equal. One after sample7.010678; this diagnostic comparison is not formal performance or all-samples-below7 certification. Formal baseline remains6.929691. No new formal gate is claimed.

com-yeua, whole-suite and phase3 remain open. Next survey the remaining existential requirement and extension-source ambiguity producers separately. Main/seed/adopted carrier unchanged. All handles collected. Meta evidence: phase3-static-member-ambiguity-refusal.json.
## Remaining method ambiguity transport scenarios

Finite next contract: existential requirement ambiguity and source-view member ambiguity retain their single selection result through the same authored method-operation ownership boundary as static trait ambiguity. Avoid a new negative-query dictionary/authority path for each message. Generalize the existing static-only cause to a member-call ambiguity family with a finite semantic kind, preserving original message per kind. Keep canonical raw public entry points as empty-origin adapters; only private authored callers carry MethodLookupOrigin. Protocol iteration/implicit requests must not pretend to be authored methods. Existing successful selections, no-candidate/rank fallbacks and all unrelated helper errors remain unchanged.

Before production edits, freeze two existing fixtures across check/AOT/ORC using725e5be0 candidate. Afterward cover raw empty origin, raw/cache/retry/drain, private owned lazy/whole/eager, exact retained kind/receiver/view/args/owner/session, modified-kind refusal, active/cursor spoof, same-text Internal helper fault and cause lifetime. Existing static24 controls and positive/LLVM checks are refactor controls; free-call remains a distinct family. Refactoring names of internal diagnostic types is allowed, not adding language surface or changing dispatch. Independent plan/final review before finite adoption. Extension branches sharing the same ranked view-selection core may be included with their exact finite kinds; implicit protocol/associated syntax without authored Method/ExtMethod remains unclassified until its own producer contract.

Review boundary correction: the out-of-range callable-entry fallback is not a source ambiguity proof. Keep its original Report; do not add SourceMethods kind. Valid selected function/entry pairs are assigned together, and that fallback lacks semantic-origin comparison. Shared kind is limited to StaticInstances, ExistentialRequirements and ActiveViews. Four-kind build20261119T202506-build-e6adad is an unadopted prototype; final source removes that unjustified promotion. New raw probe initially dispatched Method syntax with a view receiver into the existential adapter; this was test setup, not a product acceptance defect. Corrected probes dispatch by semantic kind; an isolated view-core replay tests its raw adapter with actual admitted query inputs.

Shared owner-context controls: characterize an annotated global initializer and an invoked closure containing existential overload ambiguity, beyond the two main-body fixtures. Require the intended message and preserve old/new status/stdout/stderr; establish actual Global/Closure ownership where direct raw requests expose the cause. These are context controls for the same producer, not a new source dispatch rule.

## Shared member-call ambiguity finite outcome

The existing static-only cause/map/helper is now one MemberCallAmbiguityRefusal family. StaticInstances, ExistentialRequirements and ActiveViews retain their semantic producer kind and exact negative query; kind mismatch fails observation. No additional Comp dictionary, arbitrary message dispatch or source flag was introduced. Private origin cores receive actual authored method syntax; public raw selectors and implicit protocol callers keep empty origin. The unproved callable-entry fallback retains its original Report. Old static type/helper/map names are removed from product source and internal consumers, without a competing compatibility authority. The diagnostics design states this shared boundary and excludes bookkeeping fallback from Source evidence.

Final build20261119T203241-build-b4226a passed with immutable inputs unchanged; all186Plew source files match the current product source. Four-kind prototype20261119T202506-build-e6adad is not adopted. Final12mode controls cover two main bodies plus actual Global/Closure owners: all12 retain status1/complete stdout/stderr and become Source from old Unclassified. Existing static24 and free-call21 controls remain unchanged. Native verified-owner probe checks the chosen global declaration target and actual Closure expression, raw/cache/drain, kind-only forgery, owned lazy/whole/eager. Existing full static boundary matrix, current active-owner/cursor fault, exact raw-view-core replay and same-text Internal helper faults pass. The new helper faults use actual callableParameterTypeMatchRank and groundedMethodArgMatchRank and retain location17/note through raw/owned consumers. All hooks/reranking remain in isolated snapshots. Ordinary Report native goldens and frontend-input boundary checker pass. Lifetime native and LLVM22ASanLSan250 actual-body memory checks pass.

Positive78mode checks have13 identical LLVM pairs. An additional related associated-output view succeeds in all6old/new modes,2native goldens and equal LLVM. extension_assoc_source_select is the already tracked com-4k31 rejection: all6old/new modes preserve its exact failure; it is not a passing positive or a new defect.

Matching-source alternating5pairs: before6.786687 / after6.812982 median, paired median difference0.001736seconds, all10LLVM equal and allafter samples below7. This is a diagnostic comparison, not a new formal fixed point/performance gate. Last formal median remains6.929691. Independent member_ambiguity_shared_plan_review confirms final3-kind source/design, controls and finite adoption; saved-results/source review is distinguished from independent execution. com-yeua, whole-suite and phase3 remain open; next examine remaining closure-capture refusals/capability limits using spec before assigning Source versus Limit. Main/seed/adopted carrier unchanged. All handles collected. Meta evidence: phase3-member-call-ambiguity-refusal.json.

## Capture representation limit scenarios

Canonical spec04 prohibits unique capture, while com-b1ro explicitly treats generic struct/function captures as implementation coverage, not source prohibitions. History c7df4d7a introduced closure-limit tests;85c9909f corrected setup to reach capture validation. First finite increment centralizes existing support selection in a private typed query, with existing public Bool facade and checkedCaptureCell symbolic defer/mutability unchanged. Known generic-struct and actual function-type unsupported shapes produce precise Limit; unique/unknown remain old raw Unclassified until private unique capture transport is implemented. Preserve ordering (unique generic remains unique) and all supported arrays/primitives/String/refs/enums/ordinary nominal behavior; no duplicate nominal scan to classify a false Bool.

Four used/unused generic/function fixtures move from Source-only reject to a dedicated Limit profile registered in both normal and ASan B; no skip/deletion or widening of Source-only acceptance. Generic setup uses explicit impl[T] Box[T] so capture validation does not depend on com-owb3's unresolved bare shorthand; old candidate must still reach original capture diagnostic. Keep unique3cases in reject. Verify exact Limit/normal1/reason/no sanitizer or supervisor failure, unused lazy success, controlled wrong-domain/status/reason/channel/signal rejection, raw unknown/unique fail-closed and supported mutability. Characterize generic/function substitution cases to exercise deferred declaration versus instance admission, only if their actual paths reach this producer. Check cache/retry/drain and final owned consumers without Source relabeling. New shape implementation remains com-b1ro and public capture API narrowing com-ctor; neither is completed here. Independent plan review closure_capture_domain_plan_review accepts this scope; this increment does not close com-yeua or unique Source interpretation.

Capture implementation-limit increment verified: standard build `20261119T220837-build-b2a2f1` passed; fresh 18-mode profile = 14 precise Limit refusals + 4 deferred/unrequested successes, 26 classifier controls. Existing positives 48 modes / 8 LLVM pairs unchanged; unique 9 old/new controls identical. Two fresh native probes verify support matrix, private failure replay/drain and owned failure retention. Controlled real B-worker registration, architecture boundary, and seven failure-channel tests passed. Independent review accepted finite scope; real ASan B, unique Source transport and whole gate remain open. Evidence: meta `evidence/rejection-domains/diagnostic-domain-implementation/phase3-capture-limits.json`.

## Next finite slice: unique capture source refusal

Independent plan review identified distinct origins: declaration capture rejects before appending to the successful capture plan; substitution-time rejection has an existing recorded capture. Do not fabricate a successful capture for failure. A private origin-aware core must retain the actual rejected closure expression, lexical owner and selected binding as a failure-only event. The raw public helper retains its original Report. Owning consumers validate retained provenance; they must not rerun nominal/capture selection or infer Source from cursor, rendered text or a known closure expression alone. Prefer existing retained binding ownership over another broad compiler dictionary when sufficient; inspect parameter/zero-statement and enclosing Function/Global/Closure cases before selecting representation.

RED evidence already exists in meta scratch `tmp/phase3-capture-limits/unique-controls.json`: nine before/after CLI mode controls retain the existing eight Unclassified refusals and unrequested unused ORC success. Required additional boundaries: unique struct/enum/generic, val/mut, declaration/substitution, raw/owned/cache/retry/drain, wrong session/owner/expression/binding, same-name shadowing and equal-text Internal. Preserve the preceding Limit/unknown/symbolic/positive controls. No new semantics or public API authority is authorized.

Unique capture transport finite increment verified: private origin-aware checker appends immutable failure-only rows only after its actual Unique decision. Declaration rows retain the selected binding event before any successful capture append; Instance rows additionally identify and check the existing capture and saved concrete type result. Raw adapters retain Unclassified and expose no authored origin. Fresh standard build `20261119T223010-build-4562ed` passed with unchanged product source. Six CLI fixtures × three modes give 17 Source refusals and the preserved unused ORC success, with identical stdio/status to the prior candidate. Three new source fixtures establish parameter, mutable and unique-generic boundaries. Fresh native covers raw/retry/drain, owned lazy/whole/eager, same-session independent indices and same-name bindings; controlled helper Internal keeps equal text/location/notes. A controlled cause-injection probe exercises actual Instance finalization plus capture-index/body/source-type/final-type mismatches; it does not prove source-language acceptance of unique generic arguments. Diagnostic lifetime native and LLVM22 ASan/LSan passed (243 memory checks). Existing Limit18 and normal48 controls passed, eight normal LLVM pairs equal. Independent review accepted finite scope after all process results were collected.

Evidence: meta `evidence/rejection-domains/diagnostic-domain-implementation/phase3-unique-capture-refusal.json`. Same-source alternating five-pair medians 6.881578 → 6.761176 seconds, all ten LLVM identical and samples below seven; diagnostic comparison, not a new formal fixed-point gate. Nested closure rejection remains a separate known implementation limit (`com-b1ro`), not a Source guarantee from this increment. Next classify those two known nested-closure limit producers/fixtures without implementing nested closures or weakening Source-only lanes. Whole gate, com-yeua, com-ctor and com-b1ro remain open.

Nested closure capability slice: both declaration-recording and executable-scan refusals must retain the existing text/status as Limit, never Source. Move the two existing fixtures intact into the registered capability profile (24 modes: 19 limits, 5 deferred/unrequested successes), leaving ordinary and sanitizer source-only lanes strict. Preserve generic/function/unique refusal controls and ordinary captures. Exercise raw/owned/cache retention plus the explicit scan fallback; do not implement nesting or alter its language semantics.

Nested slice verified: standard build `20261119T224817-build-1fb294` passed with immutable inputs; fresh profile24 = 19 Limit refusals / 5 successes. Five nested CLI refusals changed only Unclassified→Limit; all six nested stdio/status pairs unchanged. Unique18 and normal48 controls passed, normal LLVM8 pairs identical. Fresh `NestedClosureLimitDomains` compiled/linked/executed exit0 and exact output: declaration Record and direct scan fallback, raw retry/drain, owned lazy/whole/eager and unused lazy success. Production B-worker registration including wrong Source/sanitizer failures and architecture guard passed. Independent review accepted finite scope with no must-fix. No additional performance measurement: only failure-domain constants changed, with no processing/layout/success-path additions; preserve the prior diagnostic comparison and formal gate as distinct older evidence. Evidence: meta `evidence/rejection-domains/diagnostic-domain-implementation/phase3-nested-closure-limits.json`. Nested implementation/com-b1ro, whole gate and com-yeua remain open.

## Lexical/global callable finite closure and remaining whole gate

com-r88j and com-za4f accepted at product2172ca70, independent review and final whole `20261120T032029-test-6ec017`:329→324fail, skip0, no added/changed failures, immutable inputs. See meta `phase3-call-cache-outcomes.json` and linked lexical/global evidence. Source classification remains strict; neither this parent nor phase3 closes.

Internal CheckedProgramBoundary/DeclarationCodegenLimitBoundary expectations were independently checked against original purpose and frozen pre-change native failures. Only the capture message changes; CheckedProgram now additionally requires Limit/non-Source. Both corrected tests pass native with final2172candidate; independent review accepted no weakening. This test-only correction is later than the whole324 result, not a retroactive all-suite success. Evidence: meta `evidence/rejection-domains/diagnostic-domain-implementation/phase3-capture-boundary-expectations.json`. Generic recursion domain remains outside this correction.

## Next finite slice: ordinary free-call visibility refusal

The current2172candidate reproduces36 unchanged refusal modes (12existing inputs × check/AOT/ORC), all Unclassified. Three actual producer decisions in checkExpressionVisibility are in scope: loaded-but-unimported free name, nonambient Std intercepted name, and labels matching only invisible functions. Preserve messages, status, selection and raw API behavior.

Use one private visibility core with raw versus ordinary authored-free-call origin. Only Record after actual NoCandidate may attach origin; CachedNonStatic remains raw and nearest value/selected free calls never enter the visibility hint. At the actual failed branch retain private owner/kind/argument evidence and a closed raw-Unclassified cause. Owning consumers require matching source session, authored expression/arguments and private failed operation; they do not repeat selection or infer Source from text/span/cursor. Raw lookups cannot create or overwrite that retained event. Keep NoMatch/NonCallableBinding distinct.

Required controls: all three existing refusal kinds, raw/public/cache/retry/drain, owning lazy/whole/eager consumers, wrong owner/session/kind/argument and synthetic origins, expression0, equal-text Internal, lexical shadow/visible wrong-label and imported/alias positives; preserve named pow and existing lookup/capture controls. Qualified/synthetic rewriting without retained authored call identity is not implicitly certified; characterize it and keep it explicitly separate if needed. New cause APIs alone cannot grant classification authority.

Implementation needs independent plan review, meaningful original RED, exact candidate/runtime and diagnostic lifetime controls, applicable nonregression evidence and independent acceptance. Parent/whole green remains open. Raw baseline: meta scratch `tmp/phase3-free-call-visibility/red.json`.

Visibility increment source-native checkpoint: shared private core and closed refusal now retain actual owner/kind/argument/location; raw observations never publish/overwrite private evidence. Seven native scenarios cover three kinds, Function/Closure/Global owners, expression0, lazy unused, raw-only and post-owned raw, retry/drain, forged kind/location/session/owner/arguments, changed call/ArgRange and synthetic registration. Poisoned NoStatic/invalid Selected probes also pass for otherwise-unimported calls without emitting visibility evidence. Fresh candidate and final adoption remain pending.

An actual missing CheckedProgram adapter branch was detected by native refusal-domain assertion. The duplicate interpretation tables are removed: one read-only Comp.sourceFailureHasOwner observes the existing nine exact predicates; both owning adapters consume the boolean and preserve original reports when false. Independent plan/source review accepted this responsibility consolidation; original predicate ordering/equality is saved. Do not classify ordinary Report by text/domain or expose a new classifier authority. Evidence: meta `phase3-free-call-visibility-refusal.json`.

The first freshfd0969 candidate passed36 same-text/status refusal modes,33Source and3Unclassified, all12 internal native cases and new cause LLVM22ASanLSan (157sanitized functions/261memory checks). The3 were the qualified private fixture: genuine namespace Method→Call normalization retained module use but lost authored call origin. At that actual lexical transition, transfer the existing selector/ArgRange only for an authored Method with no synthetic site. This is preserved source identity, not a new name/visibility decision. Updated8-scenario source-native probe passes qualified raw/owned, unregistered rewrite, synthetic nonauthority, and local namespace shadow. Independent source review found no must-fix; synthetic nonpublication itself is source-checked, while runtime proves it gains no authority. Final fresh build/adoption still required.

Visibility increment accepted at **33d1011d** after final fresh build `20261120T044453-build-995cf3` (immutable,exit0),36exact same-text/status Source refusals (12existing fixtures×3modes),12exact native profiles,60old/new positive modes/10LLVM pairs, standard gen `20261120T045232-gen-e4d763`, and final LLVM/runtime identity to the actual LLVM22ASanLSan lifetime execution (157definitions/261checks). Isolated same-source5pairs medians6.942339→6.940715s, all10LLVM equal; this is diagnostic, not a formal fixed-point update. The final independent review accepted source/evidence, after fixing stale Lexical hash and intermediate metadata labels.

Whole2172 remains324fail; later internal2test corrections and these12fixture classifications are not retroactive whole-green. This parent remains open and retains its full normal/closure gate. Next characterize the existing non-array expected-context array literal refusals before adding any classification; raw/unknown context must not inherit Source from a matching diagnostic string.

## Declaration refusal slice

Seven declaration checks report Source only when both conditions hold: the
owned frontend admission requested the check (`SourceAdmission`), and the
refused declaration has its written receipt. The receipt is the authored
signature for a function, the deinit scope for a destructor, the nominal scope
whose anchor is the declaration for a struct or enum, and the implementation
scope naming the conformance for an inter-trait conformance. Public checks of
the same names are Raw wrappers and stay Unclassified. The existing async
parameter refusal, which used the receipt alone, follows the same rule.

Covered: field and payload contagion, deinit placement, parameter modes,
consuming receivers on copyable types, inherent methods on primitives, and the
owner-module rules for trait provided methods and bare inter-trait
conformances. Sixteen reject and part-reject fixtures moved to Source with
unchanged diagnostics; the normal suite went from 214 to 198 failures with no
new or changed failure. The internal control
`DeclarationRefusalFailureDomain` checks twelve refusals through both owned
entries, both caller-owned analyses and a public recheck of the failed
caller-owned state.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/declaration-refusal-domains.json).

Independent review of `4b1596d74..9d8e2446a` found no contract violation and
confirmed each receipt against its issuer.

| Finding | Disposition |
|---|---|
| No control required Unclassified inside the owned admission, so the receipt condition had no detecting test | Added at `eaaf227ce`: a record type lowers to a synthesized struct without a nominal receipt and must stay Unclassified |
| That record case is a missing producer: spec/03 forbids a unique value in an anonymous record, but the refusal comes from the synthesized struct with the file start as location | [com-gqgo](com-gqgo.md), a prerequisite of this task |
| `checkGenericUniqueArguments` assigns Source without an origin or a written use | Open in this task; see the next paragraph |
| The normal suite had not run | Run `20261212T215220-test-ce12da` on `eaaf227ce` |
| Scope queries returning Bool were named like accessors | Renamed to `hasNominalScope` and `hasConformanceScope` |
| The signature receipt is copied only to test presence | Not changed: it runs once per refusal |

Three refusals share one missing producer, unique containment at a written
type use: the Array element check (two fixtures still Unclassified, because
element registration keeps no written origin), the generic argument check
(Source without proof, also on caller-owned analysis), and com-gqgo. They
should be classified together where written type uses are admitted, not by
giving the arena-wide scans an origin argument.

Gen, deps, ASan/LSan, bootstrap and the formal self-host measurement were not
run for this slice. Its cost is one origin argument per declaration check and
receipt lookups on refusal only.

## Lowering refusal slice

A rule refused while lowering is Source only while the owned source
declaration construction is active: the private state that
`beginSourceTypeDeclarationConstruction` sets from fresh state under
`SourceAdmission` and that the seal ends. The
[diagnostics design](../design/diagnostics.md#input-failures-and-internal-invariants)
states the rule and its invariant: nothing but the syntax of admitted source
files is lowered inside that construction.

Covered: duplicate type-parameter names, default arguments on trait
requirements, labels on `extern(c)` parameters, qualified pattern paths, type
arguments on namespace segments (the syntax type path and the construction
expression), and a projected impl target. Ten reject and part-reject fixtures
moved to Source with unchanged diagnostics; the normal suite went from 198 to
188 failures with no new or changed failure. The internal control
`LoweringRefusalFailureDomain` checks eight refusals through the owned
entry and caller-owned analysis, a value-AST tree through `lowerTopItem`, and
the public span entry on a fresh compiler and on one the owned frontend
returned.
[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/lowering-refusal-domains.json).

The first candidate `a344d8586` passed a caller-supplied `written` flag to
public sinks. Independent review rejected it: any caller could claim Source.
`e3a0fc910` removes the flag. Re-review of `eaaf227ce..e3a0fc910` found no
contract violation.

| Finding | Disposition |
|---|---|
| Source authority was a free argument of public functions | Fixed at `e3a0fc910` by the private construction state |
| Refusals that depend on module bindings were Source for caller-owned analysis and prewritten state | Fixed by the same state: it requires the owned admission and a fresh compiler |
| The control covered one value-AST case and only the owned entry | Extended with caller-owned analysis, the request entry, the public span entry and a second value-AST case |
| Source now follows the construction period, not the refused input | Recorded as a design invariant. No structural guard prevents a later change from lowering a synthesized tree inside the period |
| The session comparison in the predicate cannot fail | Open below |
| Desugared nodes that the Syntax parser synthesizes were not audited | Open below |

### Existing lowering producers

The 34 sites in `src/Codegen/Lower` that assigned Source directly now use the
same construction state (`b51b28f19`): where clauses, source selections, the
view source binder, type source paths, projections, impl subjects and expose
rules. They were Source for caller-owned analysis and for caller-built trees.
The normal suite stayed at 188 failures with no new or changed failure
([comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/normal-after-lowering-alignment.json)).

Two producers in the directory keep a different proof on purpose. The callable
and conformance overlap checks take the admission `origin` because
`admitCallableDeclarations` and the overlap check also run after the seal.
`registerDeclaredFuncForAdmission` therefore reads the state for its expose
rules and passes `origin` to the checks it shares with later phases; both
agree on every current call.

Independent review of `e3a0fc910..fdbbd33ff` rejected the first candidate on
two points, both fixed in `b51b28f19`:

| Finding | Disposition |
|---|---|
| `RecordImplValueAstRejection` required Source for a caller-built tree and failed | The control was written under com-0w38 to tell the intended refusal from any other; it now requires the message as Unclassified |
| The view source binder was excluded as called after the seal, but every caller is in lowering | Moved to the construction state with a RED from caller-owned analysis |

The second review (`e3a0fc910..b51b28f19`) accepted the source change and
rejected the candidate for manual internal tests in `tests/compiler/frontend`
that still required Source from caller-owned analysis or caller-built trees.
The normal suite runs only the tests of that directory that a registered
script consumes ([com-lcu9](com-lcu9.md)). A sweep built each manual test
that asserts a failure domain against the source before both slices
(`4b1596d74`) and against the candidate, and ran every literal the test
compares as a scenario argument: 52 tests built with the plain procedure, 274
invocations, 8 tests and 45 invocations differed, all from `1` to a refused
assertion. Those eight now require the same message with Unclassified where
the input is caller-owned or caller-built. `ExtensionPublicationAdmission`
keeps Source for its three import refusals: their producer in
`Check/ModuleBindings.pw` assigns Source directly and is listed below, and the
test flips with it. After the change every invocation of the eight equals the
result before the slices. The owned-entry Source for their messages is
asserted in `LoweringRefusalFailureDomain`, except "name is not public in
the specified namespace" from a value view source. No owned-entry control
fixes that route yet; the control's second module would need a non-public
extension for it.

The confirming review found one error in that change, fixed afterwards.
`FrozenLegacyTypeProjection extension` kept Source for a refusal whose three
producers did move, and did not reach it: the scenario passed a type argument,
so the extension-argument rule refused first and the mode printed `0` before
and after the slices. A before/after comparison does not show an invocation
that failed on both sides. The scenario now passes no argument and requires
the projection refusal as Unclassified; all seven modes print `1`.

Limits of that sweep: 67 of the 119 domain-asserting manual tests do not build
with the plain compile-and-link procedure (part harnesses and tests with their
own runner) and were not executed. None of the unswept manual tests names one
of the moved messages that are written as literals at their producer; messages
passed through a variable were not matched.

Other documented modes of the manual tests fail the same way before and
after the slices; [com-lcu9](com-lcu9.md) owns their triage and the missing
gate.

Input from that inventory: `readRetainedConformanceClause`
(`src/Codegen/Mono/Call.pw`) refuses a retained row proof whose subject
differs ("conformance constraint has a different subject") through the
default `diagnosticAt`, so the refusal is Unclassified, while the sibling
refusal of a retained row that disagrees with its declaration
(`src/Codegen/Check/Bounds.pw`) is Internal. The `wrongProof` scenario of
`tests/compiler/frontend/RetainedAssociatedReader.pw` pins the current
Unclassified domain and moves with the slice that classifies this producer.

`ProjectionBoundContextControls recovery` failed before these slices: since
`9f8373f7f` lowering retains a short projection without a trait source
unselected, so `lowerFuncDecl` no longer refuses it. The mode now checks the
property it was written for directly: the occurrence stays unselected after the
failed declaration. All nine documented modes pass.

Preparing the unique containment slice found two facts outside this task's
guarantee. Inferred arrays and anonymous records that hold a unique value are
accepted ([com-kq6m](com-kq6m.md)). `reject/optional_unique` pins the old
generic-argument guard for a type the adopted specification accepts
([met-b2la](met-b2la.md)); its Source classification is unchanged here.

The unique containment slice also retires the older written-type guards that
[com-kq6m](com-kq6m.md#adopted-design) (Adopted Design 4) leaves in place:
`checkArrayElemsNotUnique` (written `Array[E]` in `monoWork.arrayElems`) and
the whole-arena `checkGenericUniqueArgs` with its spelling exemptions for the
reference cells. Written uses discharge the binder ranges that com-kq6m
publishes (`binderCapabilities`) at type-use admission instead. Remove them
only after [com-rszh](com-rszh.md): the arena walk is today the only refusal
of an inferred `Box[File]` inside function bodies.

Open, to settle inside this task:

- `patternTypeSemanticFailure` (`Registration.pw`) runs after the seal and
  assigns Source from the written type-use receipt alone. The declaration
  rule also requires the owned admission. Pass `origin` into
  `checkPatternTypeInput`.
- "an extension view does not take type arguments" still has three producers:
  the lowering state, the receipt above, and a direct Source in
  `Verify/Decl.pw`.
- The internal control reaches six of the fifteen moved functions. Nothing
  detects a site that returns to a direct Source; a structural gate over
  `src/Codegen/Lower` with an allowlist would.
- The session comparison in `sourceDeclarationConstructionActive` cannot
  fail. Remove it or mark it as an integrity check.
- Desugared nodes that the Syntax parser synthesizes are not audited. The
  compiler itself builds no value-AST inside the construction.
- Direct Source outside lowering without an admission or receipt, found by
  the review and not yet reconciled with the residual producer list:
  `Check/ModuleBindings.pw`, `Loader.pw` and frontend discovery collisions
  inside the construction; `Verify/Decl.pw`, `Check/Conformance.pw`,
  `Check/Literal.pw`, `Check/Make.pw`, `Resolve/Locals.pw`,
  `Resolve/Record.pw`, `Resolve/Preparation.pw`, `Mono/Resolve.pw`,
  `Verify/Ops.pw`, `PreparedProgram.pw` and `DeclarationProgram.pw` after the
  seal; `Backend/Llvm/CAbi.pw` and `CallExt.pw`.
  `Check/Visibility.pw` (`checkImports`, called from the nominal dependency
  admission that a Raw origin also reaches) and `Check/Unique.pw`
  (`checkGenericUniqueArguments`, to be settled with the unique containment
  slice) assign Source directly; whether caller-owned input reaches them is
  not checked.
  `Check/AuthoredTypes.pw` assigns Source directly at its admission refusals
  and is reached through the public `admitAuthoredFunctionViews`. Manual tests
  that require Source from these producers on caller-owned input flip with
  them: `ExtensionPublicationAdmission` imports,
  `ProjectionBoundContextControls requirementSignatureValue`,
  `ImplProjectionBoundOrigin signatureAdmission`,
  `AuthoredSignatureAdmission`.
