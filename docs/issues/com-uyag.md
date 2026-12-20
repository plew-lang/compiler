---
id: com-uyag
status: in_progress
deps: []
links: []
created: 2026-12-20T09:08:36Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Define projection substitution through the instance environment's root proofs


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

Implementation and GREEN (com-ghw0, com-376x). Existential runtime witness
tables. New language surface; the spec is unchanged (instantiation results
must equal what the caller's admitted evidence already determines).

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
