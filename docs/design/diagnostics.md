# Diagnostics

**Status:** Reviewed draft. This chapter defines diagnostic responsibility and failure preservation, not a stable diagnostic serialization format or a general IDE recovery framework.

## Responsibility and Authority

A domain reports why its contract failed or why permitted code merits a warning. Parsing owns syntactic failure; checking owns source meaning and source acceptance; mandatory analyses own their validity findings; native consumers own target, linking, and execution failures. Diagnostics infrastructure represents, transports, and renders those findings. It must not independently infer types, select calls, classify flow, or decide whether execution is safe.

[Syntax](syntax.md) and [source admission](sources-and-modules.md) own original source identity and provenance. [Body checking](body-checking.md) owns source completion. [Session state](compiler-state.md) owns failed request retention. [Driver and execution](driver-and-execution.md) owns command presentation, exit status, and terminal execution policy. A diagnostic message is not a substitute for any of those contracts.

Changing wording or output destination must not change acceptance, required checking, or cached failure. Conversely, adding an acceptance rule belongs in its semantic owner, not in a renderer or a string-matching test harness.

## Finding, Failure, and Presentation

Three concepts remain distinct:

| Concept | Required information | Effect |
|---|---|---|
| Domain finding | Cause, responsible operation/owner, source or generated origin, relevant context | Explains a warning or failure under the owning rule |
| Request result | Success, justified deferred obligations, or failure for the exact inputs | Controls publication and subsequent consumers |
| Rendered diagnostic | Severity, location and explanatory text, plus any supported detail | Communicates the result; does not grant or revoke execution permission independently |

An error-severity record cannot be buffered while the same required request publishes success. A failed request must carry or retain its failure even if presentation is postponed or deduplicated. Draining a warning queue, displaying an error, or suppressing a duplicate is not recovery. A domain may choose precedence among concurrent findings for presentation; that choice must not erase retained owner failure or turn another failed request into success. Pending obligations, missing facts, compiler invariant failures, and legitimate not-applicable results cannot all be represented as an empty diagnostic list.

Supplementary notes retain their own mapped source location and explanatory text within the primary diagnostic. They do not carry a separate acceptance result or replace its severity/failure domain. In particular, a binding collision preserves both the rejected binding location and the earlier binding origin; rendering must not look up names again to recover either location. Returning services and retained failures transport the complete record, including notes.

A returning compiler service propagates failure to its caller. Terminal compatibility adapters may remain only where callers still rely on termination; making such an adapter return without converting its callers would continue with invalid state. The adopted service boundary returns expected failure results and leaves their process termination to the execution/CLI adapter. Genuine admitted-state invariant violations follow the separate internal-panic rule below. This is an architectural requirement, not a claim that all old terminal sites have migrated.

Invalid user-authored source must be rejected with a diagnostic and a failed request, not compiler panic. Passing that input into a helper before establishing its admitted-state preconditions is a compiler bug, not an exception to this rule. Executing an explicit user-program or generator panic follows its separate execution contract.

Diagnostic continuation can collect additional findings after an error without authorizing publication. It must retain owner failure separately from tentative type facts, and later requests must not reinterpret those tentative facts as accepted meaning. Continuation is not a fallback overload/type selector.

## Input Failures and Internal Invariants

Expected invalid source, input/environment/tool failures, implementation or resource limits, and a validator's refusal of malformed input remain distinguishable returned failures. Only a genuine contradiction of already-established internal invariants may trigger compiler panic. Such termination is a compiler bug, never successful source rejection. It aborts without unwind, user deinit or surviving-host recovery; no new process status or diagnostic protocol is implied.

Admission must establish the preconditions before an internal consumer relies on them. That proof may be retained from the owning admission or valid producer; every helper need not repeat validation. A missing fact after a source error, a recovery placeholder, an unrequested result, or a raw malformed artifact is not by itself an internal contradiction. If input validity or the claimed admission is unproved, return and retain the appropriate typed failure instead of asserting it away. This rule also applies when a generator supplies source to a compiler parser/checker; an explicit panic in executing generator code remains a separate execution outcome.

Do not mechanically replace existing errors whose message says internal with panic. First establish exact owner, input stage, admission and failure origin. Existing returning-service errors must preserve their cause through retention and final consumers; neither a generic Failure nor an error-severity message establishes the source domain.

Compiler diagnostic values retain a producer-owned `FailureDomain`: `Source`,
`Input`, `Tool`, `Limit`, `Unimplemented`, `Internal`, or `Unclassified`.
`Limit` is a deliberate bound with no planned change, such as a fixed analysis
depth or resource bound. `Unimplemented` refuses a program the specification
admits, or whose eligibility the specification leaves undecided while an open
task owns that decision. Each producer names that open owner
(`unimplemented-owner: <task>`); `tests/tooling/test-unimplemented-owners.py`
requires the marker at every producer and an open owner for every marker in
sources and tests, so closing the owner finds the refusal to turn into support
or a `Source` rejection. Tests that expect the refusal carry the marker too;
the check validates those markers but does not discover an unmarked test,
except the closure-capture fixtures, whose test requires one per refused case.
Such a test fails anyway once its producer changes. The default is
`Unclassified`, which cannot establish source rejection. A producer assigns
`Source` only when its own operation has established a source-language violation;
being called from the frontend or wrapping a parser/validator error is not enough.
Returned results, request caches and stage conversions preserve that field along
with the original diagnostic. An internal-domain returned failure does not by
itself establish the admitted-state precondition for panic.

Declaration producers rely on one of two retained proofs. A declaration check
that reads compiler state assigns `Source` only when the owned frontend
admission requested it and the refused declaration has its written receipt. A
rule refused while lowering assigns `Source` only while the owned source
declaration construction is active. That construction starts from fresh
private state and lowers only the syntax of admitted source files; lowering a
synthesized or caller-built tree inside it would grant that tree source
authority and is not allowed. Public checks, public lowering entries,
caller-owned analysis and caller-built trees produce the same diagnostic as
`Unclassified`.

`CompileDiagnostic` is a closed structured diagnostic value. A rendered report
retains severity, domain, owned location, message and notes together. A dedicated
semantic-refusal variant may retain a checking result whose classification
depends on ownership of the input. Its raw interpretation is Unclassified;
message, location and severity are derived from that variant, not maintained as
a second editable report. Ordinary reports retain their original domain.

The diagnostic is an opaque value handle to private fixed-cardinality storage
of that closed cause sum. Public factories construct valid reports or dedicated
semantic causes; typed accessors observe a cause without granting classification
authority. A nonmatching semantic accessor means an ordinary report, not missing
or corrupt cause storage. The handle does not duplicate a presentation report
alongside a semantic cause, nor allocate another array when observing context.
Keeping the discriminant inside the owned storage makes transport independent
of the number and physical payload sizes of diagnostic alternatives.

Presentation storage remains private and value-semantic. A report's immutable
fields have one authority; copying a diagnostic or returning its String/notes
must preserve their independent lifetimes and the contents' sendability. A
returned notes array may be modified without changing the original report.
Storage must not expose reference identity, weak-reference capabilities or
mutable access. Private fixed-cardinality value storage keeps the inline
failure alternative small in success-dominant Result transport, at the cost
of allocation when a report is created. Its factory alone establishes the
storage invariant; consumers cannot construct an empty or malformed report.
This representation choice neither grants source authority nor changes the
classification or presentation of a retained failure.

The frontend's read-only retained-refusal observer selects the dedicated cause
and delegates to its exact private-event ownership predicate in one place.
It does not recognize ordinary reports by text or domain, create failure events,
or repeat lookup/checking. Owning entry adapters use that same observation to
interpret a proven refusal; an unproved cause or ordinary report is returned
unchanged. Adding a cause therefore cannot leave eager and session consumers
with independent interpretation tables.

An owned request consumer may create a Source report from such a dedicated
semantic result only when it performed the request on its own unexposed compiler
state. It must not accept an external failure for promotion, infer a class from
text, or promote arbitrary reports. Raw APIs retain the structured refusal
without granting source authority. Request caches and intervening stages keep
the variant intact, including failed re-requests; rendering is a projection and
must not flatten the canonical failure into a replacement report. This separates
semantic checking from authorized diagnostic interpretation without a global
source flag or a second ownership analysis. The diagnostic leaf stores only
owned presentation data and session-local scalar identities, not a dependency
on frontend arenas or mutable cursors. A refusal before successful expression
publication may identify its recorded receiver/input and exact authored operation.
Classification must not fabricate a successful parent fact or treat the absence
of a saved selection as proof that a member does not exist; the structural
checking owner establishes that finding. Assignment-capability refusals retain the
authored assignment and its recorded target, not an arbitrary expression with a
matching name. The statement checker supplies that origin to a private checking
core; a public direct assignment check cannot claim an authored operation. Owned
interpretation checks the saved owner and operation shape without repeating the
mutability decision or retaining unrelated RHS state.

Call-ambiguity findings retain a finite semantic kind, not text to reclassify.
Free selection distinguishes visible-declaration and numeric-overload ambiguity;
member selection distinguishes declaration, conformance-instance, view-source
and numeric-argument findings. A numeric ambiguity query runs once at its
existing selection frontier and supplies the original argument diagnostic
coordinate. It does not relocate that finding to the selector or repeat ranking
at interpretation. Errors from the query's dependencies pass through unchanged;
they are not another numeric-ambiguity result.

The raw free selector returns a typed negative outcome. Its raw observer renders
an ordinary report, while the owning call operation retains the dedicated
failure. Origin-bearing member collectors use the same semantic numeric query
and their existing authored-operation boundary. The negative event retains its
kind, owned diagnostic location, owner/session, receiver where applicable,
selector and arguments. Interpretation matches that event without another
selection or a successful parent fact. Changing kind, file/line or operation
identities cannot borrow authority from a different retained refusal.

These adapters preserve selection and diagnostic precedence: a receiver-pattern
ambiguity already established by a bare associated qualifier remains that
finding. Public raw selectors carry no authored origin. Reusing a numeric helper
in a raw single-source query or synthetic factory does not create one. An
implicit protocol query is not an authored method call merely because it selects
a similarly named requirement. A fallback caused by missing candidate bookkeeping
is not evidence of source ambiguity and must not acquire the source domain from
a nearby authored expression.

Generic call-binding conflicts retain the original transactional match outcome,
known bindings and parameter identities at the typed-term or prepared-argument
producer. A narrow private inference origin carries the actual call, callee,
selection role and source request; it does not carry an expected-result contract.
Raw inference, including Mono queries, keeps ordinary unowned reports. Errors
from dependencies propagate unchanged instead of being caught and reclassified.
The retained event binds its owned location, operand-to-parameter mapping,
callee declaration and lexical binders. Observation validates those identities
without matching types again or publishing a successful parent call.

Authored-operation identity is passive, shared evidence. A normalized named
factory with an uninstantiated qualifier can retain its original construction,
serial and arguments before its receiver type is known. This establishes an
operation, not a type context. Array-context failure admission separately
requires a valid instantiated factory receiver at capture and observation;
ordinary synthetic calls and copied source spans supply neither proof.

Opaque numeric expectation rejection belongs to the abstract generic checker.
The original rejection preserves whether its expected identity is a caller
parameter or a provided body's abstract Self, the exact operand and diagnostic
location, and its source owner/session. Private source requests propagate through
recursive field, argument and bounds checks; raw entry points cannot acquire
source authority from an active cursor. Dependencies retain their own failures.
Lower-owned numeric provenance distinguishes authored literals from synthetic
nodes with copied spans, even when both have recorded semantic owners. Failure
observation checks retained identities and literal shape without repeating the
numeric compatibility decision. Syntax provenance is not a successful type fact,
and neither its presence nor a dedicated refusal publishes a successful body.

`CompileDiagnostic.isSourceRejection()` requires both error severity and the
explicit source domain. It is a value-level query, not proof of a failed process
or an intended rejection reason. Rendering remains nonterminal and independent
of this classification. Process consumers must also establish normal failure
termination and the required diagnostic reason; abort, signal, timeout, missing
or unclassified results never become correct rejection from matching text.
The typed field does not select a public exit-code or serialization protocol.
The [private compiler failure report](driver-and-execution.md#private-compiler-failure-report)
owns the repository-internal terminal transport and its process checks.

Rust's [diagnostic levels](https://doc.rust-lang.org/stable/nightly-rustc/rustc_errors/enum.Level.html) distinguish ordinary errors, compiler bugs and delayed bugs; its [error-type contract](https://rustc-dev-guide.rust-lang.org/ty.html) retains prior error evidence. Swift's [diagnostic guidelines](https://github.com/swiftlang/swift/blob/main/docs/Diagnostics.md) similarly route ordinary invalid programs through diagnostics. Plew adopts that responsibility distinction. Rust's internal fatal-error unwind implementation is not copied into Plew's aborting panic. Returning every impossible state as ordinary source rejection would hide compiler bugs; asserting on unvalidated input would misclassify expected failure. Neither is adopted.

## Provenance and Lifetime

Diagnostics must remain meaningful after the constructing arena or temporary checking context is released. Either the diagnostic owns its necessary source identity/context or it holds an explicitly valid reference to an admitted immutable source owner. Raw body-local IDs or borrowed message pointers without that lifetime are insufficient.

Source locations refer to the original admitted file and coordinate space, not an interned spelling's storage offset or the concatenated arena's incidental position. Generated bodies retain their source origin and relevant instantiation/default/macro context through the owning representations. A generated name does not become a source anchor simply because its bytes exist in the arena.

Domain-to-diagnostic conversion preserves an existing specific source diagnostic rather than replacing it with a generic outer failure. When only an owner-level location is available, report that limitation honestly; do not fabricate a precise expression span. Unpositioned native/tool failures are legitimate when no source operation has been established as their cause.

The necessary information depends on the finding. A conflicting access needs the responsible access and its context; a missing bound needs the selected requirement/environment; a parser failure needs original syntax location. The adopted requirement is to preserve enough provenance to explain the cause. It does not require a universal large diagnostic object, serialized compiler proof, or a new cross-process schema for every finding.

## Severity, Reachability, and Recovery

Severity follows the language/domain rule. Required validity checks cannot be downgraded into warnings to obtain a build. Warning presentation cannot turn permitted code into a different semantic program. A user-configurable lint system, warning-as-error policy, stable codes, and fix-it API are separate features; this chapter does not silently adopt them.

Plew's [control-flow specification](https://github.com/plew-lang/spec/blob/main/spec/03-expressions/11-control-flow.md) distinguishes source-explicit escape/divergence from analytically unreachable code. Source completion determines the required error/warning classification. An optimizer discovering an unreachable CFG edge cannot retrospectively change the source's acceptance or expression value formation. The renderer must consume the classification rather than look for a final `give`/`return` or repeat reachability analysis.

Recovery placeholders remain distinguishable from valid syntax/types/evidence. Later consumers may use them to explain another error only under a defined continuation contract; they cannot authorize Mid/native publication. A typed internal error marker is possible implementation support, not an adopted user-visible Never/error type.

Source-program rejection, unsupported implementation facilities, malformed compiler IR, native/toolchain errors, and runtime traps retain distinct causes. Wording should identify an internal compiler failure when a required invariant is broken rather than blame a valid user program. Runtime panic/terminal lazy failure still follows its execution contract; constructing a compile diagnostic does not add unwinding or deinit guarantees.

## Repeated Requests and Ordering

Deduplication belongs to a defined diagnostic/request scope and preserves failure. Identity must distinguish unrelated owners or instances that happen to produce equal text or share a source line. Source-level warnings can be retained once for their immutable source node, while instance-dependent failures may need different context. No text-only global deduplication policy is adopted.

Within fixed inputs and an equivalent request scope, diagnostics should be reproducible enough to investigate and test. Demand execution may discover findings in a different order and may never request unrelated bodies; it need not emit the same complete list as whole-target check. Neither mode may change the rule applied to the same checked operation. Parallel traversal order or hash iteration must not silently become an acceptance rule.

Queue draining transfers presentation responsibility to the caller. If several layers render the same terminal result, duplicated messages can obscure the primary cause; adapters should define which layer emits queued warnings and which emits the returned failure. A failed native publication may have its own diagnostic after source warnings, but cannot convert the source result into success.

## Change Paths and Verification

For a new diagnostic, first identify the domain rule and authoritative result, then retain its location/context and transport it to the driver. For richer location display, change provenance and representation/rendering rather than rediscovering semantic origins or decisions in the renderer. Rendering may read retained immutable source to display snippets or map coordinates. For continuation changes, review failed-owner retention and every publication gate, not only the number of displayed messages.

Verification should cover acceptance/status as well as message content; original file-local locations after multi-file loading; direct versus synthesized origins; warning draining followed by repeated failed requests; duplicate requests; domain-conversion preservation; and returning service versus CLI termination. A golden string alone cannot prove that a failed request remains failed or that the final consumer refuses execution.

## Reference Designs and Rationale

[Rust's diagnostics guide](https://rustc-dev-guide.rust-lang.org/diagnostics.html) separates diagnostic structure, severity, spans, and presentation from the main checking path. Plew adopts the responsibility distinction without requiring Rust's localization, lint registry, error-code index, or suggestion machinery in this initial design.

Rust's [ErrorGuaranteed](https://rustc-dev-guide.rust-lang.org/diagnostics/error-guaranteed.html) records that an error was emitted. Plew's request failure must likewise remain explicit, but an output event alone is not its adopted execution-permission model. Buffering or draining diagnostics must not invalidate retained failure.

[Swift's diagnostic architecture](https://www.swift.org/blog/new-diagnostic-arch-overview/) describes using constraint-solving context and fixes to explain invalid code. Plew needs retained causes and context too, but does not adopt Swift's solver or hypothetical repair search. In particular, explanatory recovery cannot become a second successful interpretation of ambiguous source meaning.

## Implementation Evidence and Open Boundaries

Focused source inspection uses compiler revision `6fe09bc7c0e75260b3f773643921478b5020b94f`:

- `Diag.pw` defines owned severity/location/message records, a stderr renderer, and terminal compatibility adapters. Locations are unpositioned, line-only, or file/line; the representation does not provide general ranges, related-location chains, stable codes, or structured fixes.
- `Frontend.pw` retains pending diagnostics and source-owner diagnostic failures separately. `takeDiagnostics` drains the pending array. Selected `Codegen/Infer/Check.pw` paths retain owner failure during continuation and reject it at later owner checks; this is not an audit of every publication path.
- `Codegen/Emit.pw::diagnosticAt` maps source offsets through source-file ranges and counts file-local lines. Out-of-range synthetic offsets fall back to buffer-wide line counting. `fnAnchor` prefers original declaration offsets; `exprOffset` prefers retained spans and otherwise uses form/child fallbacks. Those fallbacks do not meet precise generated-origin provenance by themselves.
- Selected match/return checking queues deduplicated unreachable warnings using retained node identities. Declaration/Mid diagnostic conversion preserves embedded frontend diagnostics and maps selected ownership/access failures to user-facing messages; other errors use owner anchors or generic internal-failure reporting.
- Compiler/execution adapters drain queued diagnostics and emit returned failures. Native LLVM/tool messages also have direct stderr paths outside CompileDiagnostic. Their presence does not establish a unified structured diagnostic transport or returning API migration.

Full producer coverage, precise generated-origin chains, deduplication across all instances, every terminal call site, error recovery, and complete diagnostic ordering remain unaudited. The physical format for richer provenance is not fixed here. No compiler/test/performance run was performed for this documentation chapter.

## Retained Follow-up Investigations

[structured call failure coverage](../issues/com-lndr.md). These scoped tasks retain implementation limits or uninspected combinations; their existence is not evidence of a current defect or completed coverage.
