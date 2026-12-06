---
id: met-y2ec
status: closed
deps: [com-dkto, com-otou, com-crlm, com-a3xs, com-33v7, com-3ll9, com-k6io, com-npmq, com-hqnc, com-xnbi, com-ozft, com-5joh, com-ozen, com-ezrk, com-lyhi, com-fctp, met-d7cm]
links: []
created: 2026-11-28T00:18:18Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Preserve fixed receiver substitutions through call-pattern matching

## Contract and scope

Implement [simultaneous substitution and rigid patterns](../design/types-and-evidence.md).
Keep the original admitted call pattern and its fixed environment. Receiver,
impl, lexical Self and known method replacements belong to the caller; never
infer their children as unresolved callee binders. Argument ranking and contextual
result completion must use this same distinction and infer only remaining
callee-owned slots. This is a required child of met-wxn1, not deferred optional
optimization or a new language rule. met-wxn1 must wait for this repair.

## Evidence and cause

Meta remaining-consumer-checkpoint.json and diagnostic paths document the normal
provided expected-result repair. v27 passes all normal whole-check cases, but
Source fixture RecursiveProvidedExpectedResult.pw fails in its recursive call.
The same frozen native compiler with only its target closure explicitly typed
also refuses (recursive-provided-typed-control-v28), so result completion alone
cannot close this boundary. Preserve both tests and distinguish these evidenced
failures from unexecuted internal counterexamples.

Ranking currently substitutes receiver values into parameter patterns, then
starts the common matcher with zero argument slots. Contextual provided results
also embed fixed receiver values before constructing rigid boundaries. Both can
lose the distinction between a replacement's caller ParamId and an unresolved
callee ParamId from the same recursive declaration.

A small internal contrast must isolate the mechanism: original pattern
`(fixed: R, transform: fn(U) -> U)`, fixed R mapped to Array[caller U], unknown
callee U, expected `(fixed: Array[caller U], transform: fn(Bool) -> Bool)`.
The correct completion is callee U = Bool while the fixed replacement stays
unchanged. Execute this contrast before treating it as decisive RED.

## Implementation sequence and guarantees

1. Add small collision/noncollision/mismatch controls and confirm meaningful RED.
2. Retain original admitted patterns and explicit known receiver/impl/Self terms
   through prepared argument ranking. Reuse the existing structural matcher;
   do not add a second inference solver or recover meaning from spelling.
3. Use the same original-node boundary preparation for contextual results.
   Final parameter/result publication reads the selected completed signature,
   never a proposal or expected type. Remove competing pre-substitution paths.
4. Pass both recursive Source cases and current component22/normal whole-check
   controls. Check failed candidate substitutions do not leak into another
   candidate. Different ParamIds and mismatch refusals remain distinct.
5. Independent source/evidence review and same-source cost assessment. Do not
   add unconditional boundary allocation/construction to ordinary empty-context
   calls. Parent final CLI/gen/formal/whole gates remain required.

Excluded: new generic language semantics, query caching, met-2yhf Missing/
Ambiguous classification, backend/ABI changes and unrestricted solver expansion.

## Review and completion

Independent scope review confirms this is one finite shared boundary, suitable
as a child blocking met-wxn1. Required actions and tests above cover ranking,
expected-result completion and final use, not just a table or verifier assertion.
Normal v27 success is not completion evidence for the recursive cases. Keep this
issue open until executed controls and independent review prove the contract.

## Starting RED

ProvidedResultBoundaryMain builds an actual generic provided placement whose
receiver is Wrap[caller U], retains its original selected proof, and asks the
Direct result-completion API for an independent Bool method result. v29 reaches
the targeted assertion "provided receiver replacement was re-inferred as a
method binder" with native -6; compilation/link succeed and inputs are unchanged.
This isolates expected-result rigidity from the earlier Source ranking refusal.
The expected fixed field is explicitly the selected receiver, not a type inferred
from the implementation pattern. Extend with mismatch/noncollision/candidate
isolation before completion; do not treat this single RED as full coverage.

## Selected requirement result context

`tests/fixtures/run/requirement_contextual_callable_result.pw` reproduces a
selected static requirement through a generic bound. Its result annotation
determines the closure's `Output = Bool`, while its separate `fixed` field
retains the original receiver type. Frozen carrier `4a3de39a` rejects the
unannotated closure with “cannot infer closure parameter type”. Annotating the
closure explicitly on the same input is a JIT control with output `1\n42\n`.

The selected requirement now uses the existing result-completion operation
before checking contextual operands. The completed method arguments feed one
trait-and-method environment for the selected parameter recipe. The result
recipe is evaluated in that same combined environment when completion fills
the missing arguments. Check, JIT and native AOT passed on the fixed input;
25 existing nearby check fixtures kept their status and error diagnostics
against `4a3de39a`. This verifies result-context delivery. The original
requirement pattern and its rigid boundaries still need inspection for ranking
and completion, and the finite cost comparison and independent task review
remain open.


Checkpoint `eb051257` reached generation 2 with unchanged inputs in standard
self-host run `20261130T074137-self-host-402ebb`. The three times were
8.474893, 7.991188 and 7.991242 seconds, with median 7.991242 seconds.
The measured carrier is `5afeca248eff` (prior `4a3de39aee2e`). On the same
source in five alternating pairs, the two carriers' medians were 7.765690 and
7.790760 seconds. Input hashes did not change and each carrier's output was
stable. This measures the result context checkpoint under the 8.5-second
phase-three limit, before the remaining rigid-pattern controls.

The native `RequirementResultBoundaryMain.pw` probe injects a test main into
`src/Frontend.pw`. It supplies a fixed subject with the same ParamId as an
unresolved method argument to the selected requirement result reader. The
ordinary noncolliding control succeeds, but ruling out a second substitution
of the fixed subject fails at the targeted assertion on `eb051257`. Retaining
the original admitted recipe and the interpreted fixed subtrees at the shared
matcher boundary makes the native probe succeed, including rejection of a
different fixed subject and an immediately repeated successful proposal.
The retained public requirement fixture passes JIT and the 25 nearby check
controls have unchanged outcomes. Static requirement argument ranking and
argument inference still read a flattened parameter vector.

The same fixture now checks the parameter-pattern reader against the shared
directional matcher. The old interpreted vector inferred the method binder
from the fixed Self operand; the new reader keeps that operand rigid and
allows the second operand to infer Bool. The static rank and selected argument
inference use this reader. JIT and 25 neighboring check outcomes remain
unchanged on the isolated candidate.

Independent review found remaining two-pass substitutions of the selected
requirement in `checkSymbolicMethodArgs` (including its where clauses) and
`selectedStaticCallSignature`. It also found that contextual operand ranking
can treat a fixed subtree as an inference hole when checking an already
interpreted term. These are within the existing contract and remain open.
The direct combined-environment change in the preliminary result reader
regressed standard library checking; only the verified parameter change is
retained at this checkpoint. Exercise the production rank and a rejected
operand followed by a successful rank before treating the task as complete.

The next checkpoint routes selected requirement parameter and where-clause
checks through the admitted recipe with one receiver-and-method environment.
The selected recorder owns result computation and preserves separate projection
normalization after substitution. The first combined reader left the standard
`Format.format` result's `Output.Error` projection open. This incorrectly
rejected the following `Result[(), Infallible].value()` call in Core.
Explicit closure of the remaining projection after the single substitution
preserves that standard-library path.

`RequirementClosureRankMain.pw` now calls the production static rank on two
authored closure shapes in `RequirementClosureRanking.pw`. Before the change,
an interpreted caller binder was mistaken for a callee inference hole and
the wrong explicitly annotated closure retained a full rank. The corrected
rank is 1 for the mismatch and 2 immediately afterward for the valid operand.
Invoke the private test by injecting it into an otherwise frozen Frontend
snapshot and running from the compiler root. The whole compiler scratch build,
25 neighboring check outcomes, and check/AOT/JIT of the public contextual
requirement case passed. Final same-source timing and independent re-review
of the selected checks and final consumers are still required.

The independently surfaced existential path is tracked under [com-upis](com-upis.md).
Existing direct generic and nongeneric existential calls pass; forming an
existential with an unused generic requirement currently fails. That separate
investigation does not broaden this static requirement repair.

Independent review at `ef3ef08a` found a remaining handoff from a generic
requirement pattern to projection closure. On the generation-3 fixed-point
carrier (SHA prefix `4a539a0b31c6`), the following source-check shape fails
when the projection is written through Child. The same input naming Parent
directly succeeds. The fixture has no implementation for Process and does
not request executable code, keeping implementation conformance matching out
of the oracle.

```plew
trait Parent[A, B] { type Output }
trait Child[C]: Parent[Array[C], Bool] {}
struct Leaf {}
impl Leaf as Parent[Array[I64], Bool] { type Output = U32 }
impl Leaf as Child[I64] {}
trait Process {
    fn project[Value](fixed: Self, value: Value, projected: Value#Child[I64].Output) -> Value#Child[I64].Output where Value: Child[I64]
}
fn check[Receiver](receiver: Receiver) -> U32 where Receiver: Process {
    return receiver.project(fixed: receiver, value: <Leaf />, projected: 42U32)
}
fn main() {}
```

The call's earlier operand determines Value. The later parameter must keep
the originally admitted declaring Parent instance and projection proof.
Use this paired check to verify the repair. Separately verify rollback of a
candidate that has already bound a method argument before a later mismatch.

The scratch candidate retained the authored recipe until its method arguments
were known. Both Child and Parent checks succeed, including in the variant
using the authored reader's result directly without the generic projection
closure fallback. The first candidate preserved all 25 nearby check outcomes.
This is a positive result for the initial handoff only. Candidate rollback,
proof identity for different written occurrences and final consumers remain
to be verified.

An executable companion writes the Process implementation signature through
the declaring Parent and keeps the public requirement and caller projection
through Child. The fixed carrier refuses check, AOT and JIT at projection
selection; scratch V2 accepts check and prints 42 in both executors. Writing
Parent throughout passes on both. This isolates the call's retained selection
from the implementation-header matching path.

Independent follow-up found that V2 leaves a symbolic Parent projection when
the requirement's where clause lacks an associated equality. Ordinary
compatibility then closes it through the ambient conformance query. This
explains the simple runtime success and does not establish that consumers
reuse evidence. Contextual array, factory and closure handling must consume
the normalized output's shape without walking projection syntax as if it
were the output type. Result-only inference must interpret pending terms
after collecting independent substitutions and reject incomplete or invalid
proposals before committing. Keep the original occurrence identity and the
admitted declaring path when performing these reads.

Executing the projected-function control confirmed the contextual regression:
with `Leaf.Output = fn(number: I64) -> I64`, a typed closure isolates the
Child-owner failure and succeeds on V2. An untyped closure through Child
still fails. Through direct Parent the untyped closure succeeds on the fixed
carrier and regresses on V2. This confirms that the retained recipe must
supply the interpreted output shape to the contextual matcher; the scratch
implementation is not an adoption candidate.

A scratch V3 shape probe supplied the projected function output as one rigid
replacement before contextual recursion. Both Child and Parent now pass
with either the typed or contextual closure, and both reject an explicit Bool
parameter where I64 is required. This confirms the shape handoff. The probe
uses the ambient closure routine to obtain that output, so it still lacks
the required proof handoff. The source operation must retain the original
projection occurrence and the selected where-clause proof, follow the admitted
supertrait path, and pass the interpreted output to the same matcher used by
ordinary call arguments. Keep this proof local to the tentative candidate
until selection and reuse it after selection.

The V4 scratch candidate instead reads the instantiated authored method
clause and follows its saved supertrait path to obtain the output shape.
Four typed/contextual Child/Parent closures passed, both explicit Bool
parameters were rejected, and the canonical mixed Child/Parent executable
printed 42 in AOT and JIT. All 25 existing check outcomes matched the fixed
carrier. This version still queries the instantiated clause during each
read. Carrying the candidate-local proof into the selected signature and
the separately verified result-context and rollback paths are still required.

The closed-input path now tests the existing receiver, trait arguments and
known method arguments before allocating an instance environment. Zero
method slots are still inference holes and arity is checked on both paths.
The fixed carrier and the local candidate emitted byte-identical LLVM
for the same updated compiler sources, matched 25 existing check outcomes,
and preserved the contextual-callable and direct-Parent execution controls.
The prior proof-retention and contextual-result checks are still required.

The internal closure-rank control now binds the method parameter from an
independent first operand before trying the closure. It checks that binding
explicitly, then runs production ranking on a candidate that binds I64 and
fails on the fixed closure parameter, followed by a separate Bool candidate
that succeeds. The tracked harness passed after native compilation.

The current scratch candidate routes the argument proposal and its
proofs through the selected written call. Two projections of the same
instantiated clause share one proof in the trial harness. A trial that
fails on a later argument exports neither tentative bindings nor proofs.
Instrumentation confined to the scratch compilers counted one reused proof
at the actual call-constraint consumer in each of the argument-inference
and result-inference controls.

For expected result `(value: Leaf, projected: U32)`, the plain field now
determines the method argument before its projected sibling is checked.
Child and Parent forms pass in both field orders. Changing the projected
field's expected type to Bool is rejected without publishing the proposal.
The executable companion derives `Optional[Leaf]` and `Optional[U32]` from
the expected record and prints 42 with both AOT and JIT. The fixed carrier
rejects it at the method where check. The scratch compiler matched all 25
nearby baseline outcomes and passed the six projected-closure controls.
Normal validation `20261130T093926-test-3ac185` and independent review
are pending. The compiler product branch has not adopted this candidate.

Independent follow-up found remaining reads in `checkSymbolicMethodArgs`
and `selectedStaticCallSignature` that bypassed the retained evidence,
and a late expected-type path that dropped newly selected result proofs.
The next scratch candidate routes those reads through the operation's
constraint state and attaches late result receipts to the existing
operation. Six closure controls and both runtime result-context examples
pass. The result supplied by an outer call still needs a proof that it
exercised the late completion path. Closed receivers, exact occurrence
identity, and lexical assumptions also require coverage. In particular,
`Value#Parent.Output` under `Value: Parent[Aux = Tag]` passes when a
preceding argument binds Tag and still fails when a contextual closure
precedes that independently typed argument. The pending state must track
where-clause binder dependencies as well as the written type's children.

The normal run `20261130T093926-test-3ac185` was cancelled by its
60-second worker watchdog while compiling four compiler-embedding fixtures.
The inputs were unchanged. No whole-suite verdict is available from that run.

The deferred-clause scratch increment tracks substitutions needed by the
selected where proof even when the output type's written children omit
them. The preceding/following Tag cases now both accept, and an I64 Tag
still rejects when the witness requires Bool. It preserves the six closure
checks, the canonical AOT/JIT result and the 25 nearby baseline outcomes.

Isolating `associated_bound_failure_domain` from the stalled normal run
showed 66.53 seconds with the O0 baseline and 67.59 seconds with the O0
result-receipt compiler. Both emitted LLVM and their native executables
matched the expected output. The emitted LLVM was not byte-identical. A
standard full run requires a release-style carrier or genuine per-stage
progress; the watchdog and acceptance criteria remain in force.

The next candidate keys authored matches by recipe identity while the
ordinary matcher retains its semantic-term inputs. Pattern descent carries
the authored child recipe through parameters, closures, records and expected
results. A native control supplies the same raw term for two actual recipes:
each retrieves its own replacement, and cross-use is refused. The caller
supplies lexical premises to pending projection reads. The source control
with a caller's explicit Parent equality now succeeds, while removing that
premise rejects. The closed-receiver raw control preserves both outcomes on
old and new compilers, so it is a preservation check. Contextual closures,
positive and negative Tag dependencies, and direct and nested result contexts
passed focused checks.

The new executable result-context fixture checks direct and outer-call
expectations together. The fixed carrier refuses it; the prior scratch
compiler's JIT matches both expected output lines. The exact revised source
and fixture are frozen in the detached worktree
`tmp/phase3-requirement-validation` in the meta checkout. Official self-host
run `20261130T100330-self-host-2ec5b6` used the 8.005510-second carrier.

The frozen run reached the second-generation fixed point with unchanged inputs.
Three official samples were 8.625838, 8.046897 and 8.035648 seconds, median
8.046897 seconds. The [formal record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/requirement-occurrence-formal.json)
includes the artifact hashes. This candidate stays under the active 8.5-second limit and
remains unadopted while its independent review findings are open.

The review confirmed that the power form, trait-receiver forwarding and result
observation could lose the selected argument proposal, and that contextual
result completion could requery evidence or publish terms before validating
evidence attachment. The follow-up source in
`tmp/phase3-requirement-rigidity/requirement-proof-forwarding` forwards the
selected match, seeds contextual reading with its receipts and attaches
late receipts before publishing the resulting term. Its O0 carrier passed the
six contextual closure controls, canonical AOT/JIT, and the direct and nested
contextual result fixture. No formal or full-suite result applies to that newer
follow-up.

The missing-root internal contrast is RED on the occurrence candidate.
`RequirementMissingRootProjectionTrialMain.pw` asserts that an instance of
`Parent[Array[I64], Bool]` with no `Child[I64]` conformance cannot yield an
applicable rank or retained proof for a requirement whose input projection
was selected through `Child[I64]`. The matcher reported an applicable result
on this contrast. Carry the exact proof-read outcome to matching and preserve
valid deferred and symbolic projections without asking ambient compatibility
to select another root. The separately reproduced nominal factory context
defect has its own phase-three owner, [com-hu03](com-hu03.md).

## Exact root and result-only follow-through

Internal absence-of-Child RED is GREEN on the next frozen candidate
(`tmp/phase3-requirement-final-validation`). Focused closure 6, canonical AOT
and JIT, and check 25 confirm the matching boundary. The second formal run
`20261130T102906-self-host-60f22f` reached generation two with immutable inputs
and median 8.097144 seconds. [Formal record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/requirement-exact-root-formal.json).
This is evidence for the exact frozen source, not the subsequent edits.

Independent completion review reproduced three further cases in this same
boundary. Result-only projection borrowed Parent in a native internal probe
with a plain argument; the companion actual Child must still yield U32.
A disjoint I64/I32 overload pair incorrectly accepted an untyped literal
because the I64 declaration's unrelated associated predicate failed. An
authored projection in Child's positional argument lost its normalized term
in the declaring Parent comparison. Store the selected root and associated
output interpretation together, keep unrelated where predicates out of shape
ranking, and replay the normalized child when comparing the declared path.
The prior call row must receive the argument receipts before contextual
completion; a new call row must publish the operation and receipts together.

The subsequent diagnostic candidate sits at
`tmp/phase3-requirement-rigidity/requirement-selected-result-root`; its native
compiler is `selected-bounds-context-compiler.plewc` (SHA prefix
`d0b04b92b4d9`). The untyped width pair now refuses ambiguity, I32 alone
accepts, and I64 reaches the required where rejection. The result-only
absent/present-root internal comparison passed on the first follow-up.
The latest native compiler preserves the existing 25 check diagnostics,
passes inherited closure controls and the canonical AOT/JIT case, and allows
the nested positional projection at check time.

The nested positional Parent-written implementation fails AOT and JIT with
`requirement evidence has a different public substitution` despite check
success. Keep the selected child normalization in the actual call plan
through Mono; the current bounds reader returns only the normalized term,
discarding the evidence-specific equation needed for public substitution
replay. Before closing, verify the earlier pass also avoids waiting on an
unrelated where predicate's result-only binder; this variant of the width
pair was identified in source review and remains unexecuted. The independent
declaration-side defect when the implementation is also written through Child
is tracked in [com-vbzz](com-vbzz.md) with a call-free baseline reproduction.

The executable nested projection now returns 42 in native AOT and JIT.
Its call-plan reader forwards the actual caller's projection equations,
ordered with prerequisites first, to the existing evidence verifier and Mono
replay. The root readiness check ignores unrelated predicate binders; a
predicate that defines the projected output still defers while its RHS binder
is open. Direct paired operands verify both cases without changing overload
rules. Fixed-point run `20261130T110151-self-host-1f4a6f` for the handoff
candidate reached generation three, median 8.173868 seconds, frozen inputs
unchanged. [Formal evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/requirement-projection-plan-formal.json).

The missing-equation internal test proved RED by removing the normalizations
while keeping the plan's normalized bounds and proofs. The current follow-up
also rejects that corruption at source validation using the derived
requirements and the plan's validated equations; the intact comparison
still passes. The prior phase's suite `20261130T112801-test-1e2fca` is for the
previous formal candidate. An exact candidate review and final verification
remain before closure. `com-vbzz` still owns declaration matching.

Independent review of `552de2ba` exposed an additional exact-root route:
an authored equality on the declaring instance could bypass selected
conformance during the pattern and result read. The result-only contrast
with `Child: Parent[Output = U32]` executed RED. The paired argument/result
controls with an inherited equation now pass, including the actual Child
positive. The caller reader obtains the exact root and reads the projected
output from that proof. A declared equality alone is not a witness. The
unrelated equality remains a full where check after selection; the wrong Tag
control now reaches that check. Dependent operand and nested runtime
controls still pass targeted verification.

The normal suite on the earlier intermediates caught an embedding regression:
the new private pattern context appeared in public Comp method signatures.
Embedding inputs now reach package API closure with the new selection and
pattern contexts restricted to the compiler module. Existing diagnostic
entrances for result and bound observation and the two type-argument probes
retain their public call shapes; the production path passes the selected
proposal internally. This verification uses the unchanged fixture inputs.

Signed source `ac935348` passed the unchanged-input official self-host run
`20261130T115451-self-host-2ec5b8` at generation three. The three timings
were 8.593918, 8.130417 and 8.152929 seconds, with a median of 8.152929
seconds. The optimized candidate has identical check outcomes/diagnostics to
the fixed carrier on the 25-case compatibility set. The raw Direct and
provided-result probes pass with their explicit synthetic caller keys.
[Formal evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/requirement-projection-final-formal.json).
The same source/carrier's normal suite is `20261130T122107-test-25af70`.
The current formal candidate `5fd83f68` has unchanged outcomes and error
diagnostics on the same 25 nearby check inputs versus `ac935348`. The native
fixed-receiver, rollback, exact-root, and missing-equation probes pass.
`SelectedRequirementPlanMain` directly keeps bounds and proofs while removing
the normalization equations and requires the exact Internal refusal.

## Remaining contextual-result case

Independent review reproduced this refusal on both `ac935348` and formal
candidate `5fd83f68`:

```plew
trait Parent { type Output }
trait Child: Parent {}
struct Leaf[T] {}
struct Maybe[T] {}
impl[T] Leaf[T] as Parent { type Output = U32 }
impl[T] Leaf[T] as Child {}
impl Child {
    fn project[Value](fixed: Self, deep: Bool) -> (fixed: Self, value: Maybe[Value], projected: Maybe[Value#Parent.Output]) where Value: Child {
        if deep {
            val next = <Leaf[Value] />
            val result: (fixed: Leaf[Value], value: Maybe[Leaf[Bool]], projected: Maybe[U32]) = next.project(fixed: next, deep: false)
        }
        return (fixed: fixed, value: <Maybe[Value] />, projected: <Maybe[Value#Parent.Output] />)
    }
}
fn main() {}
```

The fixed receiver holds the caller's `Value`. The expected `value` field
binds the callee's `Value` to `Leaf[Bool]`, which makes its sibling projection
readable as `U32`. The call fails with an opaque-type mismatch. Writing
`U32` directly, or supplying a `seed: Value` argument with `Leaf[Bool]`,
passes on both versions. The analogous nonrecursive direct/associated and
provided calls also defer and then refuse contextual inference.

`completeCallTypeArguments` requires the first structural match to return
`Matched`. If a projection initially defers, the trial's independent
binding is discarded even when it is sufficient to interpret that projection.
The selected static requirement path already replays the pending projection.
Before closing, cover deferred result completion for the selected direct and
provided declarations, including the recursive same-ParamId case above.
Keep the first-pass bindings tentative, retain the fixed receiver, read the
exact projection from admitted evidence using the tentative substitutions,
and publish only after the original result and all obligations agree.
Include the plain, explicit seed, and mismatched projection controls. This is
separate from the nested argument-context case in met-fp1z. Normal validation
`20261201T073218-test-e76356` was interrupted when this missing case was
confirmed; its partial results do not certify the whole suite.

The diagnostic trial that retained the inferred arguments still left the
associated output symbolic. The callable where-clause evidence and its
handoff to the constraint planner are assigned to [com-dkto](com-dkto.md)
before the final result-completion check.

## Known-input result projection and remaining operand boundary

Independent review of `e131c933` found a competing early read for a
result projection whose input has already been inferred from an operand.
It used a general existence lookup for the fixed projection and the
selected declaration could subsequently supply a different result.
Both free and authored provided calls reject the forward-order
split-premise reproduction on the fixed compiler. The candidate
defers projected result portions to the selected declaration, retains
the exact compatible lexical output proof, and validates the final
result against the expected term. The new executable fixture succeeds
for both forms and premise orders, while the wrong output still fails.
A complete exact partial requirement receipt also skips its redundant
positional comparison and avoids comparing its proof with itself.

The diagnostic candidate passed 14 accepted and 4 rejected fixtures
in check, AOT and JIT, recorded in meta
`tmp/y2ec-known-projection.86AlSx2o/fixtures.txt`. It has yet to
pass formal self-host or final independent review. Subtasks com-dkto,
com-otou and the sibling static requirement defect com-ssla are
independently closed. A separate ordinary projected operand still
fails even with a fixed return type. [com-crlm](com-crlm.md) is a required child
so the parent cannot close with that evidence path unaddressed.

## Fully inferred ordinary result

The combined review of `97068b0b` found a distinct first-publication
path: an ordinary call with a complete substitution reads its result without
the selected evidence and is skipped by contextual completion. Both a
projected and a plain operand reproduce the error. The new required child
[com-a3xs](com-a3xs.md) owns that boundary. Keep this parent open until it
is resolved and the final controls and same-source comparison are complete.

## Self-host performance investigation

A crossed comparison of the optimized `9a16f057` and `97068b0b`
compilers separated compiler execution cost from a heavier source input.
On the same source, the newer compiler's paired median was 10.6 ms
higher on the old source and 32.1 ms higher on the current source.
With the compiler held fixed, the current source added 46.9–56.9 ms
in paired medians. Outputs matched within each source revision.
The official median changed from 8.075396 to 8.201289 s; the crossed
diagnostic samples cannot attribute that entire historic difference.

Phase tracing placed the largest measured difference on fixed input
in the frontend (+30.1–39.2 ms). A diagnostic build on the current
source recorded one pending projection read, 63 entries to the
projection equation selector, zero speculative result preparations and
zero completed proposal clauses. It recorded 127,383 calls to the
common parameter-pattern reader. Its LLVM output matched the optimized
compilers. The zero counts apply to this source only.

The parameter reader now reuses the projection classification, skips
the lexical reader for nonprojected parameters, and retains admission
and substitution for projected parameters. Independent source review
found no behavioral difference. Matched ThinLTO builds
(`20261201T142704-build-62e5f7` and
`20261201T141824-build-800be3`) on frozen `97068b0b` lowered the
median from 8.008251 to 7.974632 s. The median of eight paired differences
was -27.970 ms, with the same LLVM in all runs. The candidate passed
15 accepted and six rejected fixtures across check, AOT and JIT and
the native contextual completion test including the Raw controls.
These are development-build timings. Formal fixed point and the
remaining comparison against the original compiler baseline follow.

[Measurement evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/performance-recovery/y2ec-baseline-comparison.json).

Formal `b7be8323` reached the generation-three fixed point with immutable
inputs in `20261201T143918-self-host-1d5b93` (median 8.341261 s).
Compared on both frozen sources, the formal fixed-point binary removed
18.0–27.1 ms in paired medians vs `97068b0b`, with identical LLVM per
source. The independent performance review supports keeping it as a
bounded fast-path improvement. The higher formal median does not
measure the effect of that change on a fixed workload.

On the first post-fix crossing, residual differences from `9a16f057`
were +49.5/+54.2 ms. A fresh three-way comparison on `b7be8323` source
gave +18.9 ms for the current candidate and -0.6 ms for the first higher
formal candidate, `471c8df0`, both against `9a16f057`. The current
results therefore warrant confirmation on fixed input before assigning
a specific remaining cost. The narrow CPU sampling exercise did not
isolate a cost from the wider returned value in free candidate ranking:
the named matching stack was sparse, and optimized call boundaries
can inline visible stages. No layout change was adopted from that
sample alone.

A third fixed-input check (12 paired runs) measured paired median +22.7 ms
against `9a16f057`. Individual medians were 7.890692 and 7.882268 s, eight
pairs were slower, four faster, and generated LLVM matched throughout.
The remaining difference is small and variable across runs. A single
matched-build diagnostic trial now bounds the wider return-layout
hypothesis without modifying the published compiler.

The retained operand receipt is shared as an immutable reference. A
plain candidate carries an empty optional of the compact type, and a
rank-2 projected candidate snapshots its own values once. No mutable
candidate state escapes and canonical call storage keeps the same
evidence. The trial matched the previous ThinLTO build on the final
LLVM for frozen `b7be8323`; its median of eight paired differences
was -45.5 ms (six faster pairs). A 2,400-call projected-input control
had median paired difference -0.94 ms, within run-to-run spread, with
identical LLVM. Independent source review also verified the rare-path
allocation and evidence lifetime. The unchanged accepted/rejected
matrix and the Raw/provenance controls cover that path.

Formal `d72fa6b4` reached the third-generation fixed point with immutable
inputs in `20261201T153634-self-host-4cb42e`. The three samples were
8.718875, 8.282006 and 8.331600 s, median 8.331600 s. Its optimized binary
passed the 15 accepted and six refused fixtures across check, AOT and JIT.
The separate native Raw test passed on the development build of the exact
source change.

A second crossed comparison used the same standard timing wrapper as
formal self-host. On six paired runs per frozen source, the compiler
difference was -16.6 ms on old input and +53.6 ms on current input.
Switching only the input added 29.1 ms with the old compiler and
91.8 ms with the current one. Trace event counts and LLVM were identical
per input. Check-only on the current input measured a +31.9 ms paired
median in eight pairs (seven slower). The current-source difference is
therefore not attributable solely to source growth. The historical
formal +256.2 ms is still not fully attributable.

Trace medians placed +19.6 ms between declaration-shape checking and
unique-argument validation, distributed across the declaration frontier,
and +8.5 ms in callable finalization with unchanged recorded work counts.
The original competing contextual-result operations were absent or rare
in the probe, and optimized CPU samples did not isolate a remaining hot
operation. Independent review found no further evidence-backed local
change. A further performance recovery attempt would need to instrument
the shared source-recording, call-evidence and finalization path and
separate ARC and representation work under equivalent checked semantics.
The results above describe the comparison with `9a16f057`. The final
free-result candidate and its comparison are recorded in
[com-a3xs](com-a3xs.md).

## Remaining direct method result

The review of formal `39c6ba0b` confirmed the 16 accepted and six refused
case matrix, the third-generation fixed point (8.216938 s), and gen
`20261202T031621-gen-e4ee23` (25 pass, five intended refusals, no failures).
Both original `RecursiveProvidedExpectedResult` controls separately passed
check and JIT on the same binary.

The reviewer identified an independent result producer for a Direct method
with all method type arguments resolved. The parent check/AOT/JIT comparison
confirmed that swapping compatible caller premises changes its behavior.
The same check failure exists on `d72fa6b4`. The bounded repair belongs to
[com-33v7](com-33v7.md), a required child. The normal run
`20261202T031719-test-da1be0` was deliberately interrupted when this
gap was confirmed. It does not certify normal suite completion. Use the
final candidate after the method repair for remaining parent gates and
completion review.

A subsequent control places the projection in a Direct method parameter
and fixes the return type to I64. The forward premise order rejects in
candidate selection on the pre-fix compiler and with the com-33v7 result
repair. [com-3ll9](com-3ll9.md) is required alongside the remaining result
evidence work in com-33v7. No aggregate completion assessment is claimed
for the development candidate.

The branch-result, lexical capture, late result and projected Provided
dependencies are complete on source `a202e0f5d`. The final fixed point,
same-input comparison, exact focused matrix and 24 native profiles are
recorded in the [shared verification evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/deferred-call-context-evidence.json).
The parent's current gates are generation and the whole test suite with
known-failure reconciliation, followed by independent completion review.

Final generation `20261202T143408-gen-88d9cd` passed with 25 successes
and five intended source refusals, with immutable inputs. Independent
source review found no additional source blocker. Ordinary suite
`20261202T143530-test-6608a5` finished failed with inputs unchanged. It
used frozen `e93cbb63b` fixtures and the final `a202e0f5d` executable.
Compared with `20261130T122107-test-25af70`, the aggregate failure count
was 297 → 296. The case comparison found 12 previous failures passing
and 11 additional failures. The older adopted run
`20261127T121111-test-c32d9f` remains the historical reference for
outstanding failures already tracked through met-wxn1.

The newly observed suite blockers are [missing Source domains in eight
negative fixtures](com-5joh.md), [a runtime regression in the implicit
constraint handoff fixture](com-ozen.md), and [two internal fixtures
that still call newly private helpers](com-ezrk.md). The parent's whole
gate remains open until the owned issues and the final whole-case
reconciliation are verified and independently reviewed.

The three children above are closed. The fixed `01087470f` compiler
completed native and ASan B/C private profiles; all eight new negative
fixtures in the ordinary suite now pass. Whole suite
`20261203T080255-test-90c39f` completed with unchanged inputs and 288
failures (287 fixtures and one tooling probe), compared with 296 in the
previous run. The [two-baseline case comparison](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/whole-reconciliation-01087470.json)
records improvements, retirements, and remaining differences.

[com-lyhi](com-lyhi.md) owns inadvertent private visibility in the
conversion receipt change. [com-fctp](com-fctp.md) owns the standalone
capture-limit registration probe whose temporary tree lacks the newly
required sibling profile. Both must pass before the final suite comparison.
The final product also needs a fresh generation gate.

## Final comparison and remaining result-view repair

The tested source `97c4f753e` has an input-locked generation-2 fixed point at
8.390490 s. The historical delta did not reproduce in a six-block same-source
comparison. [Gate evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/nominal-self-selection-formal.json)
includes normal and gen comparisons, and the only new failure against the
latest suite is corrected by fixture-only `db41818af`. The exact formal
candidate passes both recursive Provided controls (Check and ORC) and the
native `RequirementClosureRankMain` case. com-lyhi and com-fctp are closed.
The remaining `source_derived_assumption_evidence` control belongs to com-fd9p.

Independent review compared the older adopted suite and found a previously
certified case, `associated_output_expected_result_view`, losing the outer
result selector's type argument inference with a projected head. The latest
exact controls distinguish this from ordinary view formation and from
argument inference. [met-d7cm](met-d7cm.md) owns the same result-pattern
handoff and is required before this parent can close. [com-f18l](com-f18l.md)
records the original contract and its accepted baseline.


## Resolution

The integrated `55bc7cd87` source restores the projected result-view
control through both observed call routes. All 17 required repairs are
closed. Native Requirement closure ranking and both recursive Provided
controls passed on the exact measured carrier. The 3,338-case normal
comparison has three improvements and zero new failures relative to the
recent suite, and gen passed. The generation-2 fixed point measured
8.249764 s and the warmed same-input pairs do not show a slowdown.
[Final evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/forwarding-and-callable-premise-verification.json)
and independent final review certify this result-pattern contract.
Remaining inherited-associated declaration and existential consumers
are reconciled under [met-wxn1](met-wxn1.md).
