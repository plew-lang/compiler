---
id: com-w8jx
status: closed
deps: []
links: []
created: 2026-12-18T15:47:31Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [generics, associated-types, overload]
---
# Normalize determined associated outputs in declaration-time structural relations


## Divergence

Spec 07 (overload distinctness, 「確定済み等式と解析限界」) compares an associated
projection after normalizing it with already determined equations, and spec 08
(com-6k7i option beta) treats only undetermined projections as possibly equal
to any type. Both declaration-time structural relations instead keep every
projection unresolved:

- Overloads: `fn g[G](a: G, x: G#Mk.Out) -> I64 where G: Mk[Out = I64]` and
  `fn g[G](a: G, x: I32) -> I64 where G: Mk[Out = I64]` are rejected with
  "cannot prove overload argument types distinct: unresolved type structure"
  (bin/plewc at compiler d1ec32842 and the 12/7 carrier ca8bf2b5f519); the
  first parameter is I64. `fn f(x: K#Mk.Out)` beside `fn f(x: I32)` with
  `impl K as Mk { type Out = I64 }` is rejected the same way.
- Existential merges (com-6k7i second review, B1): `any Pair[K#Mk.Out, I32]`
  and `fn f[G](g: G, x: any Pair[G#Mk.Out, I32]) where G: Mk[Out = I64]` are
  rejected as mergeable although both are `Pair[I64, I32]`. The 12/7 carrier
  accepted them only because no merge analysis existed.

Cause: `structuralOverlap` (`Codegen/Lower/Registration.pw`) returns Unproved
for any projection, and its callers (`callableAdmissionTypes`,
`potentialExistentialMergeConflict` via `buildBoundExistentialInterface`)
normalize only the receiver's own bound (`normalizeBoundProjectionTerm` with
the root or signature bound), not the occurrence's determined equations
(enclosing where bindings, concrete conformance outputs).

## Scope

- One normalization of a written term in its declaration environment:
  enclosing retained where-clause equations and outputs of a selected
  concrete conformance, through the retained proof evidence (no fresh name
  search, no search of general trait bounds, per spec 07).
- Used by the overload distinctness relation and by the existential merge
  analysis of com-6k7i before structural comparison; undetermined projections
  stay unknown.
- Fixtures: the overload pairs above accepted (and still rejected when the
  output is I32 or undetermined); the two existential forms accepted.

## Excluded

Inference changes; treating general trait bounds as discriminators.

## Completion

RED fixtures; implementation; normal suite; independent review.

## Scenarios

| Case | Fixture | Expected | RED (bin/plewc d1ec32842) |
|---|---|---|---|
| where output, `G#Mk.Out` / `G.Out` / `Array[G.Out]` vs I32 overloads; concrete `K#Mk.Out` vs I32 | run/overload_determined_projection | accepted, 1 20 3 40 5 60 7 80 | rejected: unresolved type structure (also on carrier ca8bf2b5f519) |
| where output equal to the other overload | reject/overload_determined_projection_equal | Source overlap error | rejected as unresolved (classification) |
| undetermined output | reject/overload_unproved_projection | unchanged | control (baseline failure owned elsewhere, classification) |
| `any Pair[K#Mk.Out, I32]`, `any Pair[G#Mk.Out, I32]` with `Out = I64` | run/existential_inherited_binding_determined_projection | accepted, 1 2 | rejected as mergeable; PASS on carrier ca8bf2b5f519 |
| same with `Out = I32` | reject/existential_inherited_binding_determined_projection | direct binding conflict at the written type | "can merge" message (diagnostic mismatch) |
| global annotation `Array[any Pair[K#Mk.Out, I32]]` | reject/existential_inherited_binding_determined_projection_global | Source conflict at the global | classification on carrier ca8bf2b5f519; Internal "no admitted term" on the first 261e7c7bb build (global annotations admitted after the pass) |
| struct field `Array[any Pair[K#Mk.Out, I32]]` | reject/..._field | Source conflict at the field | classification on carrier ca8bf2b5f519 |
| body `val c: Array[any Pair[G#Mk.Out, I32]]` | reject/..._local | Source conflict at the annotation | classification on carrier ca8bf2b5f519 |
| closure parameter `any Pair[G#Mk.Out, I32]` | reject/..._closure | Source conflict at the parameter | classification on carrier ca8bf2b5f519 |

## Implementation (2026-12-19)

- Recipe admission records `admittedTypeUseTerms` for projected written
  occurrences; `admittedTypeUseTerm` is the reader.
- Declarations: `checkAdmittedDeclarationExistentials` runs after
  `admitAuthoredFunctionViews` and `admitGlobalAnnotations`, which moved into
  the declaration phase because global annotations are declaration type uses.
- Bodies: the record helpers that admit body types pass the request to
  `admitRequestedBodyTypeUse`; the block-start check judges only occurrences
  already admitted.
- Overloads: `callableAdmissionTypes` reads `admittedCallableParameterTerm`
  (pulling signature or requirement admission on demand). The bound loop
  remains only for parameters with no written occurrence.
- Normal suite on 261e7c7bb: 196 failures, the same set as
  `20261218T150822-test-b06d8e`.
- f8220b3ca: normal suite `20261219T054038-test-fce04f`, 196 failures, same
  set. Self-host `20261219T055408-self-host-e86d21`: fixed point, median
  9.005034 s, within the 9.5 s limit set by the user on 2026-12-19.
  Same-source alternating comparison shows no compiler slowdown (old
  8.3615 s, new 8.3415 s, identical LLVM; meta
  `evidence/source-aggregate-facts/w8jx-same-source-timing.json`).
- 9f83215b9: normal suite `20261219T081036-test-368415`, 196 failures, same
  set as `20261219T054038-test-fce04f`, inputs unchanged; the ten new fixtures
  pass. Self-host `20261219T082426-self-host-450422`: passed, inputs unchanged,
  median 8.957567 s.

- d3195b581: normal suite `20261219T085349-test-e0db93`, 196 failures, same
  set, inputs unchanged; the three value view fixtures pass. Self-host
  `20261219T090721-self-host-7591b5`: passed, inputs unchanged, median
  9.097425 s.

- 02debc4a6 (reuses saved value view receipts): normal suite
  `20261219T093843-test-c7195e`, 196 failures, same set, inputs unchanged.
  Self-host `20261219T095209-self-host-23797b`: passed, inputs unchanged,
  median 9.048552 s.

## Independent review (2026-12-19, revision cdef40d7c)

No contract violation in this task's diff; scenarios met except the
`overload_unproved_projection` control. That fixture's classification failure
is part of the reject-classification residual owned by
[com-yeua](com-yeua.md). Findings and their handling:

- Implementation `Self` in a written existential type reads as the
  existential receiver (pre-existing): filed [com-lq0g](com-lq0g.md); the
  types-and-evidence sentence now names the exception.
- Out of scope, filed: [com-3pyg](com-3pyg.md) (unknown type names in unused
  signatures accepted), [com-57sr](com-57sr.md) (trait, implementation and enum
  bodies silently drop unrecognized tokens, including a trait-side
  `type A = X`), [com-7gpq](com-7gpq.md) (a conformance may leave an
  associated type unbound). `where P: Pair[I32, I32]` is accepted, contradicting
  [com-z05k](com-z05k.md)'s premise; recorded there.

Review follow-up (2026-12-19):
- Body side fails closed (9f83215b9). Expression-owned type uses are admitted
  before their expression's check, so that check now requires an admitted
  term; block-owned uses are checked again after the block's last statement
  (statements after a source control transfer are already rejected; execution-
  unreachable statements are still recorded). Probed positions: let in nested
  blocks, match arms, for and if-let bodies, closure parameters and nested
  closure bodies, function literals, casts, generic construction heads, unused
  and generic functions, global initializers, execution-unreachable code; all
  reach the Source conflict and none the Internal guard.
- Fixtures (ccd7a72d9): run `overload_determined_projection_positions`
  (implementation-wide where, generic implementation output, `Self#Mk.Out`,
  requirements by inherited binding and by where) and
  `existential_inherited_binding_determined_distinct` (`Out = I64` with
  `Out = I32` accepted); reject `existential_inherited_binding_undetermined_projection`
  (control), `..._determined_projection_impl_where`, and
  `overload_determined_projection_{impl_where,requirement_inherited,requirement_where,concrete,generic_impl,self}_equal`.
  On the pre-task compiler all are RED except the two controls
  (undetermined, requirement where).
- Second review (revision 8af8d75cf) found that 9f83215b9 broke value views:
  their written type arguments were admitted later, inside
  `recordTraitValueView`, so a projected `any` argument reached the Internal
  guard in both accepted and rejected programs (f8220b3ca handled them).
  d3195b581 admits them with the request origin before the expression's
  check (`admitValueViewArguments`) and passes the proofs to
  `recordTraitValueView`. Fixtures (8cd73e02e, RED on 9f83215b9): run
  `existential_inherited_binding_determined_value_view` (bound and chained
  call forms), reject `existential_inherited_binding_determined_value_view`
  and `..._value_view_call`. All 48 reviewer probes give the same result as
  f8220b3ca.
- Third review (revision 16a711a89): no contract violation; completion
  conditions met. Its cost note: d3195b581 re-admitted value view arguments
  on every re-recording, where the saved-fact fast path had skipped them;
  02debc4a6 reuses the receipts the saved fact retains, as cast targets do.
  Earlier admission changes which of two errors comes first when both the
  view receiver and a projected argument are wrong; that now matches
  unprojected arguments and casts (diagnostics.md leaves the order to the
  domain). Out-of-scope findings filed: [com-m5oj](com-m5oj.md) (composed value view loses Source), [com-mvsf](com-mvsf.md) (type-qualified instance call Internal), [com-lhy1](com-lhy1.md) (cumulative self-host increase).
- Focused review of 02debc4a6 (2026-12-19): no contract violation; reusing
  the saved receipts is sound (receipts do not depend on the receiver, facts
  are only saved after a successful judgment, Mono replay unchanged, LLVM IR
  identical to d3195b581). Optional: the `markAdmittedRecipeTypeUses` loop
  in the value view branch (predates this task) could move to the uncached
  branch as cast targets do. Task closed.
- Cost: `checkAdmittedRecipeExistentials` now exits in gen mode before
  collecting the recipe; the collection itself is kept (a nested `any` can
  sit below a root without one).
- The cumulative self-host increase since `02729111a` (8.442 s to 9.005 s,
  mostly at 6ecd451) is not caused by this task; it is worth its own
  investigation under validation.md's accumulation rule.

## Progress (2026-12-19)

- Overloads: `callableAdmissionTypes` now reads a projected parameter through
  the declaration's admitted signature reader (`readCallableParameterPatterns`,
  retained recipe equations) when the parameter's authored scope names its
  function. run/overload_determined_projection passes and
  reject/overload_determined_projection_equal reports the Source overlap
  (local worker checks; normal suite not run). Not yet settled: the previous
  `traitBoundTypeTerm` loop over signature bounds still runs for
  requirement/Raw scopes and must be replaced or justified.
- Existential merge analysis: user decision 2026-12-19, refined option A:
  the existential binding checks read the written type after its retained
  equations (the shared `checkAuthoredTypeRecipe` admission, which every
  scope kind uses and whose `sourceTerm` every consumer reads). Previous note: The written-type
  check (`checkSourceTypeUsesWithOrigin`, nominal-dependency phase) runs before
  `admitAuthoredFunctionViews` publishes the retained equations, and the
  design does not say which environment that check normalizes in. Options:
  A. run the existential binding checks where each written type's retained
     equations are admitted (signature, implementation bound, nominal, body
     admission) and read the normalized term there;
  B. keep the check at the written-type phase and normalize there from the
     scope's declared premises and concrete conformances, duplicating the
     equations admission later records.

### Finding while implementing refined A (2026-12-19)

The recipe admission has the normalized term but not the Source authority the
diagnostics design requires (owned admission request plus written receipt;
`captureSourceTypeUseFailureEvidence(occurrence, origin)`). The owned
written-type checks have the authority but run before admission:
declaration uses at the nominal-dependency phase (before
`admitAuthoredFunctionViews`), body uses at block start (before the lazy
`admitBodyTypeUse` calls in record resolution, which carry no request origin).
Either the request origin is carried into recipe admission (declaration
entrypoints through a retained admission origin, body admissions through the
record functions that call `admitBodyTypeUse`), or the owned existential
checks run after admission for each origin, reading a per-occurrence admitted
term recorded by the recipe admission.

### Decision: the owned check consumes the admitted term (user, 2026-12-19)

Recipe admission stays authority-neutral: it produces the admitted term and
receives no request origin. The existential binding agreement is a judgment
over that term, so the owned type-use check, which holds the origin and the
written receipt, runs it on the admitted term.

Reasons, from the design:
- diagnostics.md separates the semantic check from the authorized Source
  interpretation, keeps authority with the owned request consumer, and avoids a
  global source flag. Admission is memoized and pulled on demand; an origin
  inside it would make the domain depend on the first caller, and declarations
  would need a retained admission origin, close to that flag.
- types-and-evidence.md: consumers read projections from the admitted reader,
  and Source type-use admission consumes that result.
- com-kq6m already places written-type formation checks on the admitted term
  and receipt, with the domain from origin and receipt.

Placement:
- Declarations: split the owned check by dependency. Checks admission depends
  on (visibility, projection member selection, function-type signature, `any`
  formation) stay at the nominal-dependency phase. Existential binding
  agreement runs in an owned pass after every declaration admission, reading
  the admitted term of each occurrence. com-yeua's and com-gqgo's written-type
  discharge belongs in the same pass.
- Bodies: body types are admitted lazily by the record helpers that call
  `admitBodyTypeUse`, all called from `recordExprWithOrigin` or
  `recordStmtWithOrigin`, which hold the request origin. One owned entry there
  calls `admitBodyTypeUse` and checks the admitted term with that origin; the
  origin goes one hop to the record helpers, not into admission.
- New fact: a common reader of the admitted term per written occurrence (the
  admitted occurrence receipt). A term with no projection is its own admitted
  term, so the existing early check stays valid for it. A projected occurrence
  without an admitted term is an internal-contract gap and fails closed.

Settled since: the declaration pass fails closed on a projected `any` with
no admitted term (Implementation), and bodies fail closed since 9f83215b9
(Independent review follow-up). Recipe admission assigns `Source` directly for some refusals (view
selection, cycles); whether a raw entry reaches them is not checked.
