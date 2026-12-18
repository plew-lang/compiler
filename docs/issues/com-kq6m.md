---
id: com-kq6m
status: closed
deps: []
links: []
created: 2026-12-13T04:52:26Z
type: bug
priority: 1
assignee: Koji Murata
tags: [frontend, ownership, generics]
---
# Refuse inferred arrays and anonymous records that hold a unique value


## Problem

The compiler accepts an array or an anonymous record that holds a `unique`
value when the container type is inferred. [spec/03](../../../spec/spec/01-basics/03-values.md)
makes forming an anonymous record with a unique value a compile error, and
[spec/06](../../../spec/spec/02-type-system/06-generics.md) lets an ordinary
`[T]` binder, which is how [spec/02](../../../spec/spec/01-basics/02-basic-types.md)
and the standard library declare `Array[T]`, accept copyable types only.

At compiler `b51b28f19`, with

```plew
use @Std/Io only { print }
unique struct File { pub val fd: I64  deinit { print(self.fd) } }
pub impl File { factory }
fn take[T](xs: Array[T]) {}
```

each of these bodies of `main` compiles:

| Body | Result |
|---|---|
| `val xs = [<File fd=1 />]` | accepted |
| `val xs = [<File fd=1 />]  val ys = xs` | accepted; the array of unique values is copied |
| `mut val xs = [<File fd=1 />]  xs.append(<File fd=2 />)` | accepted |
| `take(xs: [<File fd=1 />])` | accepted; `T` is inferred as the unique type |
| `val pair = (a: <File fd=1 />, b: 1I64)` | accepted |
| `val xs = [(a: <File fd=1 />, b: 1I64)]` | accepted |
| `val xs = [<File fd=1 />]  val f = xs[0]` | `internal error: declaration function 1 ownership verification failed: partial move`, Unclassified |

The same types are refused when written: `Array[File]` by
`checkArrayElemsNotUnique`, and a written record through the synthesized struct
([com-gqgo](com-gqgo.md)). `checkArrayElemsNotUnique` reads
`monoWork.arrayElems`, a monomorphization work list that lowering fills from
written `Array[E]` types, so an element type that only inference produces is
never checked. The body check `checkSourceGenericUniqueArguments` exempts
`Array` to avoid temporary inference terms and does not look at record terms.
An inferred `Box[File]` or `Optional[File]` is refused by that body check.

Found while preparing the unique containment slice of
[com-yeua](com-yeua.md).

## Guarantee and Scope

An array literal whose element type is unique, or an anonymous record literal
that holds a unique value directly or transitively, is refused, with the type
inferred. The refusal names the array or record rule, points at the literal,
and is a source rejection under the retained proof of the body that forms it.
The literal's final type decides: the array rule reads the element slot of the
recorded `Array[E]`, not the child's own type, so the unique concretes boxed
into `Array[any P]` by
[any_array_unique_concrete](../../tests/fixtures/run/any_array_unique_concrete.pw)
are not an array refusal; that fixture injects a unique Self into an ordinary
`any P`, which spec/08 forbids, and [com-vp0o](com-vp0o.md) owns its outcome.
The element read above ends as that source rejection, not as an internal error.
Arrays and records formed by substituting an inferred unique type argument into
a callee's signature (`fn mk[T](x: T) -> Array[T]`) are refused at the call by
[com-rszh](com-rszh.md); written types by com-gqgo and com-yeua.

## Excluded

Written type uses ([com-gqgo](com-gqgo.md) and the type-use slice of com-yeua),
capability markers and `Optional[allowunique T]` ([met-b2la](met-b2la.md)), and
unique values behind `Ref` handles.

## Repair Design

**Design comes first.** This is not a missing check to add beside the existing
ones: the place where a unique value in a container is decided has to be
settled from the design before any test or code changes. The first deliverable
of this task is that design, written here and in the design documents it
amends, and reviewed. A point the design documents do not decide is raised as
a design question with its options; it is not settled inside the repair.

Three unrelated mechanisms refuse a unique value in a container today, and
none is the one the design names:

- `checkArrayElemsNotUnique` scans `monoWork.arrayElems`, a monomorphization
  work list of written `Array[E]` types.
- `checkSourceGenericUniqueArguments` walks every recorded type term of a body
  after the fact and refuses an applied type with a unique argument, with
  `Array` exempted. It neither reads the binder's declared range nor points at
  the instantiation ("used as one somewhere").
- A record is refused only because the field-contagion check rejects the struct
  that lowering synthesizes for it ([com-gqgo](com-gqgo.md)).

[Capability contracts](../design/types-and-evidence.md#capability-and-conditional-selection-contracts)
make declaration checking publish the allowed capability range of each binder,
and [capability discharge](../design/generics.md#capability-discharge-and-witness-admission)
makes the instantiation consume that saved contract, without rewalking and
without a second source diagnostic. Under that contract `Array[T]` is an
ordinary copyable-only binder with no exemption, and the same discharge covers
written and inferred arguments.

Questions the design step answers:

1. Which producer publishes the capability range of a binder, and what the
   saved contract holds, for `Array` and for user generics alike.
2. Which recorded fact of an inferred expression is the instantiation that
   discharges the range, so that temporary inference terms are not refused and
   the diagnostic points at the formation.
3. Where the anonymous-record rule is decided: a formation rule of the record
   type, or the capability of a structural aggregate.
4. Which of the three mechanisms above are removed, and what replaces the
   fail-closed role each one has today.
5. How the written-type refusals ([com-gqgo](com-gqgo.md), the unique
   containment slice of [com-yeua](com-yeua.md)) take their receipt from the
   same producer. Both wait for this decision.

### Adopted Design

Inspected at compiler `924083f34`. One well-formedness relation decides a
unique value in a container: every argument position of a type has a
capability range, published once by its producer, and every place that forms
a type discharges it once, at the formation, against that saved range.

1. **Producer.** Declaration lowering publishes a range on each binder's `Bind`
   (`lowerTypeParamBinds`, the one sink for function, method, impl, nominal,
   trait and extern binders), beside `isSendable`: `Copyable`, `UniqueOnly` or `AllowUnique`, the three
ranges of spec/06.
   The anonymous record publishes no binders: spec/03 and spec/02 fix every
   record field position to `Copyable`. Associated types are `Copyable` until
   capability markers exist. Until [met-b2la](met-b2la.md) parses markers, the
   producer is the only reader of an interim source for the range. By user
   decision (2026-12-18, question 1, option A) the whole pre-migration
   reference surface of `@Std/Core` is `AllowUnique` until
   [met-op15](met-op15.md) migrates it: the binders of `Ref`, `MutableRef`,
   `WeakRef`, `WeakMutableRef`, the cells `StrongRefCell` and `WeakRefCell`,
   the impls whose subject is one of them, and the reference intrinsics
   `refNew` … `weakMutableLock`. They are identified by declaration identity
   (the declaration in `@Std/Core`), not by spelling, so a user type named
   `Ref` is `Copyable`. Every other binder is `Copyable`. This keeps every
   program accepted today; the weak types stay wider than spec/03's
   `WeakRef[R]` until met-op15, which removes them from the list, and met-b2la
   replaces the list with written markers. No consumer changes on either.
   This is the endpoint for consumers and a recorded compromise for the
   producer's input.
2. **Discharge of an inferred formation.** The fact that forms the type, read
   once its type is final at owner completion
   (`checkSourceTypingObligationsWithOrigin`, after `activate`): the owner's
   `SemanticAggregate` facts. An `Array` aggregate discharges `Array`'s binder
   with the argument of its `resultTerm` (the slots' `targetTerm`, after any
   boxing), never a child's own term (`SemanticAggregateElement.term`); a
   record aggregate (`resultTerm` is a record) discharges the record rule on
   each field term of `resultTerm`. Reading the final fact, not every recorded
   term, leaves the temporary `Array[Sq]` of a boxed literal unseen. The
   discharge runs once the owner's recording is complete and before its call
   constraints are admitted (`prepareLexicalBodyUncached` runs
   `admitRecordedBodyCallConstraints` before the obligations check), so a
   literal is refused before a call that receives it; RED verifies the
   aggregates are final there.
   Calls and nominal constructions discharge their callee or declaration
   binders with the selected instance arguments: call templates in
   `prepareCallTemplateConstraints` (before its no-bound return), constructions
   on their aggregate; [com-rszh](com-rszh.md) owns those. A symbolic argument
   discharges through its own binder's published range (abstract checking).
3. **The record rule** is a formation rule of the record type, not a derived
   capability of a structural aggregate: spec/03 forbids forming it because no
   place can declare the outer type unique, so a record never becomes unique.
   A field position admits a term the capability relation proves copyable:
   not a declared unique nominal, not a binder or projection whose range is not
   `Copyable`, and not a record with such a field. Transitivity follows: a
   copyable nominal cannot own a unique field (field contagion), and an inner
   record is itself refused.
4. **Removal.** Each old mechanism is removed by the task that takes over its
   role, and keeps failing closed until then:
   - `checkSourceGenericUniqueArguments` (globals-only body walk): its inferred
     `Box[File]`-shaped refusals move to com-rszh's call and construction
     discharge; com-rszh removes it and the `checkGenericOwnership` flag.
   - `checkArrayElemsNotUnique` (written `Array[E]` in `monoWork.arrayElems`)
     and the whole-arena `checkGenericUniqueArgs` with its name exemptions:
     written type uses move to the written-type discharge below; the
     [com-yeua](com-yeua.md) unique containment slice removes them, after
     com-rszh: the arena walk also refuses inferred `Box[File]` in function
     bodies, where the body walk does not run. The
     exemptions name the same reference surface as the interim list but by
     spelling; the written discharge reads the published ranges instead.
   - Field contagion on the struct synthesized for a record stays as the
     fail-closed backstop ([com-gqgo](com-gqgo.md)).

   This task removes none of them: after it, the inferred array and record
   formations are refused at formation, as Source, before any of them runs.
5. **Written types** discharge the same relation at their type-use admission,
   with the admitted written term and the type-use receipt; com-gqgo (records)
   and com-yeua's slice (arrays and applied nominal types) consume the same
   binder ranges and record rule.

**Diagnostic and domain.** The refusal names the rule ("a unique value cannot be
stored in an Array; wrap it in Ref[T]" / "an anonymous record cannot hold a
unique value; declare a named `unique struct`") and points at the literal. It
is an ordinary report whose domain comes from its origin and receipt, as
`sourceMethodVisibilityDomain` does: Source only when the owned checking
request (`SourceRecordOrigin.CheckingRequest`) completes the owner that
authored the literal; a raw or caller-owned completion keeps the same
diagnostic Unclassified. Receipts: `authoredArrayLiterals` covers only empty
literals and is extended to every authored array literal (the empty-literal
readers check `elements.len` themselves); record literals have none
(`authoredConstructions` covers named constructions only), so lowering adds an
authored record-literal receipt, kept across `replaceConstructionExpression`.

**Cost.** One pass over the owner's aggregates at completion, each field or
element term checked once; no arena walk.

### Formation Sites Outside This Task

Other positions with a capability range are formed elsewhere and fail today
with internal errors (review probes): an associated binding `type Item = File`
for an unmarked (copyable-only) associated type, and a unique type conforming
to an unmarked (copyable-only) trait, whose provided body then forms `[self]`.
spec/08 fixes both ranges; [com-q71d](com-q71d.md) owns their discharge at
associated-binding and conformance admission. Injecting a unique Self into an
ordinary `any P` is com-vp0o's.

### Design Decisions

User decisions 2026-12-18 on the two questions the spec and design left open:

1. **Interim range of the standard reference surface: option A.** The whole
   pre-migration reference surface is `AllowUnique` until met-op15 (item 1 of
   the adopted design). The alternative, only spec/03's `Ref`/`MutableRef`,
   would reject existing positives (`weakref_match_temp`,
   `mid_readonly_weak_cell`) and `Ref[File]` method calls once com-rszh
   discharges call binders, pulling met-op15 into phase three.
2. **Domain of a refusal by a range narrower than the spec:
   `Unimplemented`.** `Optional`, `Result` and the other spec
   `[allowunique T]` binders stay `Copyable` until met-b2la; a refusal they
   cause is a spec-admitted program this compiler does not support, so it is
   neither Source nor the permanent `Limit`. [com-6k7i](com-6k7i.md) adds the
   domain; com-rszh uses it and names met-b2la. Array and record refusals stay
   Source: spec/02 and spec/03 forbid them.

### Design Review

Independent review of `73388c844`: not ready for RED. Fixed in `9fa3a6e33`:
record literals had no authored receipt (added to the design); the boxed
unique fixture was wrongly listed as preserved (spec/08, com-vp0o); two ranges
instead of spec/06's three; the array rule must read the recorded element slot;
the Source path and the order against call constraints were unspecified;
missing scenarios (empty literal typed by a call, defaults, closures,
statement position, record inside a construction, Unclassified control); the
guarantee claimed call-formed arrays (com-rszh's); com-yeua's guard removal
needs com-rszh first. Uncovered formation sites filed as com-q71d. The two
questions it raised are decided above.

### Scenarios

Reject, each Source at the forming expression, in check and run modes; written
without the `deinit` of the reproduction:

| Body | Rule |
|---|---|
| `val xs = [<File fd=1 />]` | array |
| `val xs = [<File fd=1 />]  val ys = xs` | array, at the literal |
| `mut val xs = [<File fd=1 />]  xs.append(<File fd=2 />)` | array |
| `take(xs: [<File fd=1 />])` | array, at the literal |
| `val xs = [[<File fd=1 />]]` | array, the inner literal |
| `val pair = (a: <File fd=1 />, b: 1I64)` | record |
| `val nested = (p: (a: <File fd=1 />, b: 1I64), c: 2I64)` | record, the inner literal |
| `val xs = [(a: <File fd=1 />, b: 1I64)]` | record, the element |
| `val xs = [<File fd=1 />]  val f = xs[0]` | array; no internal error |
| a global initializer `val g = [<File fd=1 />]` | array |
| `take(xs: [], x: <File fd=1 />)` (empty literal typed by the call) | array |
| a literal in a parameter default, a field default, a closure body, a statement position | array / record |
| `<Optional.Some v=(a: <File fd=1 />, b: 1I64) />` | record, the inner literal |
| `(a: (), b: <File fd=1 />)` | record |
| the same literal under a raw (caller-owned) completion | same diagnostic, Unclassified |

Preserved: `[Ref]`-wrapped unique values and records holding a `Ref`, records and arrays of copyable values and of a
copyable binder inside a generic body, an empty literal with an expected type,
and the existing written-type refusals (`array_unique`, `generic_unique_arg`,
`optional_unique`) with their current reasons.

### RED

Fixtures: `tests/fixtures/reject/unique_array_literal*.pw` (11) and
`unique_record_literal*.pw` (6), each with an `.err` that pins the rule and the
literal's line; positive control `tests/fixtures/run/unique_container_controls.pw`.
At the candidate `b51b28f19` (`bin/plewc`), through the reject worker: 16
compile (`classification=1`) and `unique_array_literal_element_read` ends in
`internal error: declaration function 1 ownership verification failed`; the
control passes. The raw-completion Unclassified control is added with the
implementation, where the private owner path exists.

### Result

Implemented at `6ecd45179`:

- **Producer.** `Bind.capability` (`CapabilityRange`: `Copyable`,
  `UniqueOnly`, `AllowUnique`) is set by `lowerTypeParamBinds` and indexed by
  ParamId (`binderCapabilities`, non-`Copyable` only). Each lowering site
  passes the declaration that owns its binders: the nominal or function name,
  or the impl subject's head. `interimBinderCapability` answers `AllowUnique`
  for the listed reference surface only when the declaration is in
  `modules.coreModule`.
- **Discharge.** `checkSourceContainerFormationsWithOrigin`
  (`src/SourceContainerFailures.pw`) reads the owner's final aggregates, and
  those of its nested closures, after `completeSourceConversions` and before
  `admitRecordedBodyCallConstraints`, and for a global before
  `prepareGlobalCallTemplateConstraints`. The array rule reads the element
  argument of `resultTerm`. The record rule reads `resultTerm` recursively:
  a declared unique nominal, a binder whose range is not `Copyable`, or a
  record holding one is refused. A diverging literal (`EvaluationOnly`, no
  result) forms no value and is not read.
- **Receipts.** `authoredArrayLiterals` covers every authored literal, and a
  new `authoredRecordLiterals` names the slot and serial (no field range, so a
  rewrite that keeps a record literal keeps it). The domain is Source when the
  origin is the current session's checking request for the lexical owner and
  the receipt matches; otherwise it is Unclassified with the same report.

Reliance (completion 3): the compiler and the standard library build and reach
the self-host fixed point with the rule. No existing fixture failed in the
normal suite, so none relies on the accepted forms.

Tests: the 17 RED fixtures and the run control pass. Internal harness
`frontend/ContainerFormationCapabilities.pw` (input
`fixtures/ContainerFormation/Main.pw`) checks that the Core binders of `Ref`,
`WeakMutableRef`, `StrongRefCell`, `refNew`, `weakMutableLock` and the `weak`
method are `AllowUnique`, and the same-index lookup agrees. It checks that
Core `Buffer`, a user `struct Ref[T]` and a user generic are `Copyable`. It
also checks that the same refusal is Source with the receipt and Unclassified
when the slot's serial no longer matches it. Normal suite
`20261218T071237-test-fe9b5c`: the failure set equals the baseline
(196, no new or fixed failures).

Self-host `20261218T072639-self-host-c35cf4` (carrier `ca8bf2b5f519`): inputs
unchanged, fixed point at generation 3, wall 8.965250 / 9.045990 / 8.694019 s,
median 8.965250 s (limit 9.0). Same-source pairs (both binaries compile
`6ecd45179`'s `src` with `scripts/diagnostics/measure-self-compile.sh`, six
alternating pairs, load average about 2): the `b51b28f19` compiler (sha256
`510f424d`) has median 8.580 s and the new generation-1 compiler (`a6bb84e4`)
8.551 s, with identical LLVM output (`85532b91`) in all twelve runs
([data](../../../evidence/source-aggregate-facts/kq6m-same-source-timing.json)). The rule
adds no measurable cost; the formal median varies with execution conditions.

Domain controls: both owner-completion sites pass the current session's
checking request for the owner itself, so the Raw and foreign-root branches of
`sourceContainerFormationDomain` are unreachable today; the Unclassified
control is the lost receipt (serial mismatch) in the internal harness. The
check reads the origin at completion, not the one saved when the literal was
recorded, as the design states.

The old mechanisms stay as designed (Adopted Design 4): com-rszh and com-yeua
remove them, so completion 4's removal is owned there.

## Completion

1. Answer the design questions above from spec and design, record the adopted
   design and the paths it removes, and obtain an independent review of the
   design before RED. Stop and ask when a question cannot be derived.
2. Establish RED with reject fixtures for each accepted row and the internal
   error row. Write the fixtures without the `deinit` of the reproduction
   above, so that a later rule about where a destructor is declared cannot
   become their refusal reason.
3. Check whether the compiler, the standard library or existing fixtures rely
   on the accepted forms before changing acceptance, and record each one found.
4. Implement the adopted design. Its replaced mechanisms are removed by the
   tasks that take over their roles (Adopted Design 4: com-rszh, then
   com-yeua's unique containment slice), not here. Run the normal suite and
   the self-host fixed point, and obtain an independent review.

## Independent Review and Closing Record

Reviewed by an independent subagent at compiler `9ebc465db` (implementation
`6ecd45179`, RED `a1ae2d9c8`): no blocker. Its own probes confirmed Source
refusals at the literal for call results as elements, uncalled generic bodies,
impl and provided bodies, `if`/`match` results, an indexed record literal,
`for` sources, `[move f]`, unique enums, an array inside a record and a closure
in a global initializer; acceptance of `Array[any P]` boxing, `(a: self.v)` in a
generic body and a user `struct Ref[T]` body; the 17 fixtures under the old
carrier (16 compile, one Unclassified internal error) and the new one (all
Source); the four empty-literal readers; the record receipt across
`replaceConstructionExpression`; and the suite and self-host evidence against
the committed inputs.

| Finding | Disposition |
|---|---|
| Completion 4 asked to remove the replaced mechanisms, against Adopted Design 4 | Completion 4 now states the removal owners |
| com-yeua did not record the removal of `checkArrayElemsNotUnique` and `checkGenericUniqueArgs` | Recorded in com-yeua's unique containment slice, after com-rszh |
| worklog and `evidence/self-host-history.txt` not updated | Updated and committed with this record |
| Raw data of the same-source pairs not reachable | Saved under `evidence/source-aggregate-facts/` and linked above |
| Raw and foreign-root domain branches have no reaching path | Recorded under Domain controls above; the receipt control covers Unclassified |
| `Bind.capability` has no production reader; synthetic `Bind` copies keep `Copyable` | Kept: the field is the declaration fact and `binderCapabilities` the index consumers read; consumers that start reading `Bind.capability` (com-rszh, com-q71d) must read the lowered binders, not synthetic copies |
| The array rule tests copyability directly, not Array's published range | Kept: `Array`'s binder is `Copyable`, so the result is the same; com-yeua's written discharge reads the published ranges |
| The non-`Copyable` binder branch of the record rule and the value-AST producer sites have no test | Kept: no source inside `@Std/Core` forms such a literal, and the compiler builds no value-AST for source declarations; com-rszh's call discharge will exercise the published ranges |
| Minor costs: `moduleOf` per binder list, a 15-name list per Core declaration, one receipt per literal | Kept: no difference measurable in the same-source pairs |
| `termProvenCopyable` treats an out-of-range term as copyable | Kept for now: aggregates record arena terms, so an out-of-range term is an internal invariant breach this check does not diagnose; com-rszh, which extends this check, makes it an internal error |
| `fn g[T](x: T) { [x] }` called with `File` ends in an internal error | Same root as com-rszh; added to its problem |
| `compiler/tmp/capture-limits-*` accumulates after each normal run | Filed as [com-xpcy](com-xpcy.md) |

Closed with completion 1 to 4 met: the design and its review above, RED at
`b51b28f19`, the reliance check (none), the implementation with the normal
suite `20261218T071237-test-fe9b5c` (failure set equal to the baseline) and
the self-host fixed point `20261218T072639-self-host-c35cf4` (median
8.965250 s).
