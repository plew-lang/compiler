---
id: com-uyag
status: open
deps: [com-n8s6, com-eetl]
links: []
created: 2026-12-20T09:08:36Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Define instantiation-time conformance and projection reads under per-term coherence


## Problem

The design leaves no single owner for closing an associated projection whose
receiver is a type parameter of the instance being built. Two paths exist
today and disagree:

- Body reads (`groundTermForBody` -> `closeBodyProjectionTerms`,
  src/Codegen/Mono/Ground.pw) substitute, then close a remaining projection
  with `environment.proof` or, failing that, a fresh `traitPatternProof`
  selection on the ground receiver. That fresh selection is the Rust model
  (select again at monomorphization). Plew selection depends on view sources,
  extension shadowing and scope, so it can differ from the proof the caller
  admitted; the design already forbids it (frontend-handoffs section 5).
- Retained witness replay (`replaySelectedWitnessContext` ->
  `finishRetainedWitness`, src/Codegen/Mono/InterfaceEvidence.pw) substitutes
  only and closes a projection only through saved
  `ProjectionNormalizationStep`s. A source-selected unconditional witness
  whose binding holds a caller projection (`Array[T] as Iterable`,
  `T := G#Mk.Out`) has no step, so it stays Deferred: [com-lr5x](com-lr5x.md).

## Adopted direction (user decision, 2026-12-20)

Follow the Swift substitution model: an instance environment is the
replacement terms plus the root proof of every conformance clause it
satisfies, and substituting a projection `P#Trait.A` reads `A` from the root
proof that justifies the projection (directly, or along a retained trait
path for a derived conformance). It never selects again. The instance
environment already holds the roots: `InstanceEnvironment.constraints`
(`CallableConstraintBinding`: source clause, bound, proof, read by
`readRetainedCallableConstraint`), the selected `environment.proof` of a
provided body, and the condition proofs of a conditional witness plan.
Retained trait paths exist (`appendRetainedTraitPath`).

Primary sources read for the decision (Swift main): include/swift/AST/SubstitutionMap.h,
lib/AST/SubstitutionMap.cpp (`lookupConformance`: stored root first, then the
conformance path; global lookup only for invertible or unrequired protocols),
lib/AST/ProtocolConformance.cpp (specialized conformance witnesses substitute
the generic witness with their own map), docs/Generics/chapters/
substitution-maps.tex, conformances.tex, conformance-paths.tex. Rust
(rustc-dev-guide resolution/monomorph, rustc_ty_utils instance.rs,
`codegen_select_candidate`) selects again at monomorphization, sound only
under global coherence. Zig checks generic bodies only per instantiation and
has no bounds. Reasons Swift gives and Plew shares: conformance of a type to
a protocol is not globally unique (retroactive, overlapping, library
evolution), so the caller selects once and the callee uses only the supplied
evidence; only roots are stored because every derived conformance is
recomputable along a path that depends only on the signature.

## Revised direction (2026-12-21, supersedes the adopted direction above)

The open decision below was resolved by changing the language instead of
choosing between the two models: [com-n8s6](com-n8s6.md) records the user's
decisions (competing paths are declaration errors; an extension overrides a
conformance at most once and colliding extensions are rejected where a view
set forms; the term decides; edge projections stay abstract in bodies;
generic bodies cannot form view sets). Consequences for this contract:

- Every type term, views included, has at most one conformance per complete
  trait instance, so a lookup on a closed term is a function of the term.
  This is the coherence Swift's current model relies on.
- Decision 4 makes a bound-derived path an existence proof only. With
  `K: B`, `impl B as A` and `extension E { impl K as A }`, the root
  `K#E: B` read along the edge gives the edge's witness, but `K#E`'s `A` is
  E's override. The strict root model's "derived conformance recomputed
  along a retained path" is therefore wrong under the new spec; instantiation
  reads the substituted term's unique conformance. Direct roots the caller
  admitted remain and must agree with that read; whether they stay an
  authority or become a checked cache is decided in the contract rewrite.
- Projections through edges are not reduced in bodies (com-sc6a), so a
  body-side projection is either a direct premise's output or abstract until
  the term is known.
- Research questions: 1 the type term is the complete authority, no hidden
  roots in identity; 2 a bound-derived path satisfies a member condition
  (no competing path can exist); 3 moves to com-7ebd.
- The contract text written at 9da2a518b (types-and-evidence "Instance
  substitution through root evidence" and its synchronized sections), the
  review dispositions below and the inventory owners are re-derived from
  this direction: notably com-fmbo's removal of `instantiateBoundProof`'s
  query flips (a term query is the legitimate read; the bug is a query that
  ignores the term's views or disagrees with an admitted root), and
  com-ghw0's "read root along a path" becomes "read the term's conformance".

Prerequisites: com-n8s6 (spec text), so the contract cites the adopted spec,
and com-eetl (source-side design), which edits types-and-evidence section 5
first.

## Approach

- Whenever a choice is at all uncertain, consult Swift's design (the primary
  sources above, and further chapters of docs/Generics such as
  archetypes.tex and generic-signatures.tex) before deciding, and record what
  Swift does and why.
- Do not copy Swift blindly. Check every borrowed rule against Plew's own
  specification and adopted design: view sources and extension shadowing,
  explicit selectors and scope, conditional conformance and source priority,
  same-type predicates, CoW value semantics and capability rules,
  monomorphization with existential runtime witnesses, and the saved-evidence
  states (Missing / Deferred / Ready). Record each point where Plew differs
  from Swift and why the borrowed rule still holds or how it is adapted.
- Where the new contract conflicts with an existing design elsewhere, suspect
  the existing design too rather than bending the new contract to fit it.
  Do not shy away from a large redesign or reimplementation when the evidence
  shows the existing design is wrong; record the conflict, the options and
  the chosen resolution, create owned tasks for the resulting work, and stop
  for a decision when the choice changes spec semantics or is a heavy
  architectural judgement.

## Questions this task answers (deliverables)

1. Contract text in the design: types-and-evidence section 4 (projection
   substitution reads the root proof; failure states Missing / Deferred /
   Ready unchanged, concrete Deferred still fails), generics.md associated
   projection row, frontend-handoffs section 5 (what a saved
   `ProjectionNormalizationStep` still means), body-checking where it names
   the iteration proof. Record the adoption reason and why the Rust re-select
   model and options A/B of com-lr5x were not chosen.
2. Root resolution: for a projection `P#Trait.A` in an instance, how the
   justifying root is identified (clause identity, not spelling), which roots
   each environment kind carries (function/method clauses, implementation
   clauses, provided-body proof, conditional witness conditions, associated
   clause bounds such as `type Item: Required[...]`), and when a trait path
   is needed. Same-type predicates (`Parser[Output=I64]`) remain conditions
   checked at admission, not stored equations.
3. Inventory of every instantiation-time projection closure and every saved
   equation consumer, classified as: replaced by root reads (com-ghw0),
   redundant saved data to retire (com-376x), or still required with reason.
   Start from Ground.pw `closeBodyProjectionTermsRecording`, Mono/Call.pw
   `traitPatternProof` use near the source-admission call, Mono/Resolve.pw
   projected proofs, InterfaceEvidence.pw `replayProjectionEquations` /
   `replayProjectionNormalizations`, conditional witness and call-constraint
   plan `normalizations`.
4. The new meaning of the internal harness
   tests/compiler/frontend/RetainedProofEquationContexts.pw: childMissing /
   nestedMissing currently require that a witness with its saved equation
   removed does not become Ready. Under root reads the equation is derivable
   from the condition root (`Token: Parser`), so the guarded failure becomes
   a missing or foreign root or path. Define the replacement assertions
   (missing root, foreign root, wrong path, cycle) without weakening
   detection.

## Excluded

Implementation and GREEN (com-ghw0, com-fmbo, com-47yn, com-376x,
com-958x, com-rov3, com-sc6a, com-d0na). Existential runtime witness tables.
The spec change itself is com-n8s6; this task cites it.

## Completion

Design documents updated and cross-checked for stale text and links; the
inventory recorded here with an owner per row; the harness redefinition
recorded for com-ghw0. When the design is complete, an independent review
checks it from these viewpoints, with each finding dispositioned here:

- Fidelity to Swift: where the contract borrows Swift's model, it matches the
  primary sources, and every deviation is deliberate and justified.
- Conflicts with Plew's own specification and design: view and scope
  selection, conditional conformance, same-type predicates, capabilities,
  existentials and the saved-evidence states; none is silently overridden.
- Conflicts with other existing design: each conflict found is recorded with
  whether the existing design or the new contract changes, and the existing
  design was questioned rather than accommodated by a patch.
- Consistency: one owner per fact, no remaining reselection path, and the
  inventory and harness redefinition follow from the contract.

## Progress

### Contract written (deliverables 1 and 2)

[types-and-evidence: Instance Substitution Through Root Evidence](../design/types-and-evidence.md#instance-substitution-through-root-evidence)
is the new owner. It defines the instance environment as parameter map plus
root evidence, names the root producers, makes projection substitution atomic
(justifying premise -> root -> retained derivation -> declaring conformance ->
output substituted in that conformance's environment), applies the same rule
to abstract proofs, keeps first-concrete admission only for trait-subject
derivations, keeps the Missing / foreign / Deferred / Ready outcomes, treats
same-type predicates as admission conditions, makes saved equations
derivable data that must agree with the root, and records the Swift rationale
and Plew's deviations. Synchronized: generics.md section 5 intro and table
rows, frontend-handoffs.md section 5 (conditional normalization), the
associated-clause paragraph of types-and-evidence section 5, the comparisons
(Rust re-selection not followed, Swift model adopted), architecture.md stage
table. body-checking section 5 (iteration retains the canonical requirement
and its proof) and checked-body-storage (caller evidence bound to callee
binders) already agree and are unchanged.

Root identification (deliverable 2): a projection's justification is the
evidence recorded when it was admitted (an authored premise of the same
subject and exact trait instance, or a derivation from one); the root is the
environment entry for that premise by declaration-bound identity
(`CallableConstraintBindings` source clause; `environment.proof` for a
provided body or trait-self; a selected witness's condition proofs and its
conformance's associated-clause and supertrait rows). A trait path is needed
when the premise is not the declaring trait (supertrait, associated clause,
trait-subject edge). Spelling and receiver structure never select it.

### Conflicts with existing design and their resolution

- generics.md section 5 said instantiation "establishes the unique concrete
  terminal witness" as "legitimate concrete selection". With roots admitted by
  the caller with a unique source path, that selection repeats a decided fact
  (and can miss caller-scoped facts such as a module-internal conformance).
  Resolved by changing the existing design: concrete witnesses are read from
  roots; the only query left is first-concrete admission of trait-subject
  derivations (a Plew construct Swift lacks), owned by
  [com-fmbo](com-fmbo.md). architecture.md's "first concrete witness
  selection" row changed with it.
- frontend-handoffs section 5 made saved conditional equations the authority
  for replay. Resolved: condition proofs are roots; saved equations are
  derivable, must agree, and are retired or kept as checked caches by
  [com-376x](com-376x.md).
- types-and-evidence section 5 attributed an associated-clause receiver's
  conformance to first-concrete admission when a caller fixes it. Resolved:
  the caller's admitted root determines it.
- Spec check: no spec change. Spec 06 (instantiation does not change meaning)
  and spec 08 (conformance visibility, existential formation binds every
  associated type) support the contract; spec 09 (views are part of the type
  term) means a viewed subject's root keeps its view.

### Inventory (deliverable 3) and owners

Source-time closure and selection under lexical assumptions (Check, Resolve,
Infer and Frontend callers of `closeBodyProjectionTerms`,
`recordConditionTypeNormalization`, `traitPatternProof` during declaration
checking) is the reference site and stays. Rows that run for an instance:

| Row | Disposition | Owner |
|---|---|---|
| Ground.pw `closeBodyProjectionTermsRecording` `traitPatternProof` fallback for an instance | read root | com-ghw0 |
| Resolve.pw `resolveTy` -> `resolveAssocProjection` -> `assocBindingFor` / `concreteConformanceProof` (Cursor, Existence query); `assocItemRef`; `chainValueArgIndex` | read root, remove Cursor path | com-ghw0 |
| InterfaceEvidence.pw `replaySelectedWitnessContext` binds/self grounding by substitution only | read root (com-lr5x) | com-ghw0 |
| Call.pw `instantiateStaticMemberProof` -> `instantiateBoundProof` (AssumedBound, AssumedSupertraitPath, AssumedTraitPath root, TraitSelf); `rebaseInterfaceBound` | read root | com-fmbo |
| Call.pw `checkFirstConcreteSourcePath` | keep: first-concrete admission of trait-subject derivations | com-fmbo (restrict to that case) |
| Call.pw `providedPlacementCandidates` / `providedBodyProof` / `providedBodyEvidence` canonical fallback and its `selectWitnessConditionEvidence` miss | verify producer or read root | com-47yn |
| Call.pw `callArgumentConversion` existential boxing reached from Mono | verify producer or read root | com-47yn |
| Bounds.pw `environmentWithCallableConstraints` Declaration branch, `checkSelectedCallableBounds` | expected declaration-root producer; confirm | com-47yn |
| Resolve.pw `selectWitnessConditionEvidence` at witness selection | keep: producer of a selected witness's condition roots | - |
| `replayDeclarationAssumption` / `readRetainedCallableConstraint` | already reads roots; becomes the shared reader | com-ghw0 / com-fmbo |
| Saved equations: `WitnessConditionPlan`, `ConformanceAssociatedEvidence`, `ConformanceSupertraitEvidence`, `SelectedCallConstraints`, `CallableConstraintEvidence.Requirement` normalizations; instantiation replay of `AuthoredTypeViewProof` equations | derivable; retire or checked cache | com-376x |
| Source-occurrence receipts of written types (`AuthoredTypeViewProof`, `AuthoredSignatureViews` at source) | keep: reference-site decisions | - |

### Harness redefinition (deliverable 4)

tests/compiler/frontend/RetainedProofEquationContexts.pw keeps its
environment (`Input[Token] as Source where T: Parser`, child binding
`Leaf[T#Parser.Output]`, nested `Leaf[Leaf[...]]`). Under root reads the
equation is derivable from the condition root `Token: Parser`, so:

- childMissing / nestedMissing become positive: with no saved equations the
  child binding replays Ready and closes to `Leaf[I64]` /
  `Leaf[Leaf[I64]]` from the root (assert the exact term, not only Ready).
- New rootMissing / nestedRootMissing take over the old negative guard: the
  witness's condition plan without the `T: Parser` proof must not become
  Ready, and no conformance query may run (the panic message keeps "repaired
  ... by query").
- New foreignRoot: a condition proof for another subject or trait instance is
  rejected as an error.
- wrongOutput / foreignEquation stay: a saved equation that disagrees with the
  root is rejected (derivable data must agree).
- cycle, associated and retainedOutput unchanged.

com-ghw0 implements this together with its behavior change.

## Independent review of 9da2a518b and dispositions

Reviewer: independent-reviewer subagent, revision 9da2a518b (meta
7bfa660d). Not complete. Findings (severity order) and disposition:

1. Contradicting text remains: types-and-evidence section 5 ("instantiation
   must establish the unique terminal witness"), architecture.md section on
   instantiation ("may select the concrete witness ... for the first time"),
   body-checking section 8 ("first legitimate concrete witness selection");
   ambiguous "construct first concrete witness" wording in
   checked-body-storage, name-lookup, compiler-state, generics. Accepted; the
   rewrite depends on the open decision below.
2. First-concrete admission scope differs between documents and is narrower
   than `checkFirstConcreteSourcePath` (Mono/Call.pw), which admits every
   open-subject proof except AssumedBound(Function|Requirement): a path that
   does not use a trait-subject edge can still compete with one that does for
   a concrete subject (`impl[T] Array[T] as Iterable`, `impl P as Iterable`,
   `impl Array[Key] as P`). Accepted: define it as "a source path admitted
   for an open subject that a concrete subject can make compete with another
   path"; com-fmbo must keep that check and inventory fixtures expecting
   instantiation-time ambiguity.
3. Trait-subject shared bodies (`impl B as A`): spec 09 forbids carrying the
   caller's view, concrete path or instantiation order into the body; the
   draft's "selected proof of a provided body" root and "a viewed subject's
   root retains its view" could license that. Accepted: the body's
   `Self: B` premise is not read from the caller's path; it is admitted per
   concrete Self without a selector (current code does this through
   first-concrete admission).
4. Swift rationale misstated: Swift assumes coherence ("at most one
   conformance", conformances.tex) and requires local lookup to agree with
   global lookup; "look up once and save" is its future direction, not the
   current reason. Swift also falls back to global lookup for invertible
   protocols and for parameters fixed to concrete types. Accepted; rewrite
   depends on the open decision.
5. "A module-internal conformance holds only inside its module" contradicts
   spec 05 (conformance is a global coherence fact; an internal impl hides
   only method access). Accepted: remove this rationale and the
   module-internal scenarios in com-ghw0 / com-fmbo.
6. Root identification is not implementable as written: a projection term
   records receiver, trait instance and member only, and body grounding
   substitutes before closing. Accepted: define the derivation on the
   unsubstituted term from declaration premises (binder identity,
   associated clauses, supertraits), as Swift derives conformance paths from
   the signature; state the rule for equivalent premises; com-ghw0 must
   restructure substitution and closure into one operation.
7. Nominal where clauses (`struct MyStruct[T] where T: SomeTrait`, spec 05)
   have no root: type terms carry no evidence and `DeclarationBoundRef` has
   no nominal kind. Swift uses global lookup there and relies on coherence.
   Open decision below.
8. frontend-handoffs section 5 paragraph covers only conditional witness
   condition roots, not com-lr5x (an unconditional witness whose binding
   holds an outer binder's projection). Accepted: projections in a retained
   witness are substituted through the roots of the environment owning their
   binder (witness conditions for impl binders, the outer instance for
   caller binders).
9. Capability-condition evaluation that selects a conditional candidate
   branch at instantiation (generics, types-and-evidence capability section,
   spec 06) conflicts with "the one instantiation-time query". Accepted:
   exclude it as evaluation of saved capability predicates, not conformance
   selection.
10. Harness redefinition lacks the wrong-path case; rootMissing should run
    with and without saved equations. Accepted.
11. Reasons for rejecting com-lr5x options A and B are not recorded.
    Accepted.
12. com-376x also depends on com-fmbo; com-47yn on com-ghw0; one owner for
    the shared reader row; `replayProjectionNormalizations` lives in
    Check/Obligations.pw. Accepted.
13. Closures and local functions inherit the outer roots; worklog lacks
    com-fmbo and com-47yn. Accepted.

## Open decision (resolved 2026-12-21, see "Revised direction")

Findings 4, 5 and 7 remove the Plew-specific reasons given for "never query
at instantiation" (views are part of the type term, and conformance is a
global coherence fact by spec), and show a case with no root to read. The
choice is between:

- Swift's current model: an abstract premise is always read from its root
  (this alone fixes com-lr5x and the Cursor paths); a query on a closed,
  view-carrying subject is deterministic by coherence and is a legitimate
  read at instantiation, required to agree with any root or saved decision
  for the same fact; nominal where clauses use that query.
- Strict root model (Swift's stated future direction): every instantiation
  fact is read from roots, so nominal type terms must carry their
  where-clause roots (a context substitution map inside the type term),
  changing type identity, interning, equality and mangling.

### Research before deciding (2026-12-20, user asked to question the premise)

Probes compiled with `bin/plewc` and run (sources in scratch, not fixtures):

- Same concrete type, two `R` conformances in one program. `impl P as R`,
  `impl Q as R`, `S: P`, `S: Q`; `viaP[T: P](a) = a.r()` prints 1 and
  `viaQ[T: Q](a) = a.r()` prints 2 for the same `S`, while
  `needR[T: R](S)` is rejected as ambiguous. With associated outputs,
  `viaP(s)` has type `I64` and `viaQ(s)` has type `Bool`. In Plew a
  conformance is not a function of the concrete type, so a query on the
  substituted subject cannot replace the root: the "Swift current model"
  option above is unsound here, not merely less elegant.
- The path a root takes is already spelled in type terms by trait views:
  inside `g[U: P + Q]`, `viaP(a)` has the writable type `U#P#R.Item`, and
  `U#R.Item` is rejected as having no unique path.
- Not every root is spellable. With `impl[T] Box[T] as R` (direct),
  `impl P as R` and `Box[Key]: P`, `f[T](b: Box[T]) = b.r()` uses the direct
  root and prints 2 for `Box[Key]`; `#P` selects the P path, but no view
  selects the direct path (`#R` is rejected). Spec 09's claim that a
  disambiguating `#` always exists does not hold when one path is direct.
  Today this is latent because a concrete impl root reduces every projection.
  Nominal where clauses (spec 05) would expose it; they are not parsed yet
  (`parseStructDecl` reads no where clause).
- The compiler answers the same shape two ways. A method call through a
  bound-derived path (`viaP`) is accepted; a member condition
  `fn get() where Self: Q` called from `probe[T: P]` with `S: P, S: R`,
  `impl P as Q`, `impl R as Q` is rejected after instantiation with
  "ambiguous conformance" (first-concrete re-admission). Spec 08 rejects the
  existential form (`any P` is not a `#P` selector) but says nothing about
  the generic form.
- Bare `Box[Key].r()` in the direct-vs-path setup resolves to the direct
  impl without a diagnostic, while `needR(Box[Key])` is ambiguous; no spec
  rule gives the direct conformance precedence.

Swift sources (docs/Generics/chapters/conformances.tex "Coherence" and
"Future directions"; SE-0143 "Multiple conformances" and "Overlapping
conformances"; GenericsManifesto "Retroactive protocol refinement";
include/swift/ABI/GenericContext.h; docs/ABI/Mangling.rst):

- Swift guarantees coherence only by allowing at most one conformance per
  type and protocol, and bans overlap, blanket protocol-to-protocol
  conformance and retroactive refinement, citing ambiguity and the dynamic
  cast runtime. Under that ban a global lookup equals the root, so storing
  is unnecessary.
- The book's future direction ties storing a nominal type's context
  substitution map, and doing each lookup exactly once, to correctness "in
  the presence of overlapping conformances", calling it a major undertaking.
  Swift meets overlap only by accident (retroactive duplicates, subclassing
  with library evolution) and accepts inconsistent behavior with a warning.
- The runtime already treats conformances as type identity: witness tables
  are key arguments that are "part of the identity of the context", and
  retroactive conformances are mangled into bound generic arguments.

Spec differences that produce the design difference: Plew admits
overlapping conformance declarations (trait-to-trait `impl B as A` beside
direct and conditional impls) and resolves them at use (ambiguous means not
conforming, `#` selects); it records path choices in type terms as views and
keeps containers invariant over them (spec 09); it has no downcast or runtime
conformance search (spec 08); it forbids re-searching at instantiation
(spec 06, 08); and it has no same-type-to-concrete `where` predicates
(spec 06), which removes Swift's other global-lookup case.

Questions these findings raise for the user:

1. Whether a type term must be the complete authority for its roots (every
   root spellable as a view, which needs a selector for a direct path), or
   may carry roots no view can spell (hidden roots in identity, like Swift's
   runtime key arguments).
2. Whether a bound-derived path (`T: P` giving `T: Q` through `impl P as Q`)
   satisfies a member condition at instantiation, as the root model says,
   or is rejected like the existential case in spec 08.
3. Whether nominal where clauses supply capabilities to the type's members
   and fields (which requires roots for the type), or only restrict
   formation.
