---
id: com-otou
status: closed
deps: [com-dkto]
links: []
created: 2026-12-01T09:34:46Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Prove where clauses before completing projection-free contextual calls

## Contract

A contextual call result is publishable only after the original selected
callable's result and all its declared where clauses agree with the completed
arguments. The absence of associated projections in the result only changes
type matching. It does not waive the original where proof. Keep raw and
authenticated Source refusals distinct. Follow [Body Checking](../design/body-checking.md)
and [Generics](../design/generics.md#declaration-bound-evidence-transport).

## Confirmed failure

The native probe for [com-dkto](com-dkto.md) constructs a contextual invocation
of `project[T]()` with a source type that implements `Output` and lacks
`Needed`, where the declaration requires `T: Output, T: Needed`. In the
projection-free variant, change both the result's second field type and its
constructor from `Maybe[T#Output.Item]` to `Maybe[U32]`. The expected
result still supplies `T` through its first field. With the com-dkto WIP
source, the raw completion returns success and changes retained facts before
the ordinary constraint verifier could reject the call. The trace and native
probe are in meta `tmp/dkto-projection-free.yBldfVYR`. In the deferred
projection variant of the same probe, com-dkto's local constraint check
returns refusal without committing.

The Direct Matched branch of `prepareCallTemplateResult` skips the
constraint preparation used for Deferred. Check equivalent contextual
entry points that bypass preparation on an empty signature projection list.
The problem affects readiness and publication, independently of the final
whole-program refusal.

## Completion

- Reuse the same local proof preparation for every applicable contextual
  completion with declared constraints. Keep the genuinely unconstrained
  path cheap. Confirm that a selected declaration, its substitution, and
  normalizations are not reconstructed or re-queried at the final consumer.
- Cover ordinary direct accept/refuse, a projected control, and relevant
  method forms. Check refusal nonpublication at the actual entry points,
  context evaluation, source diagnostic, constraint transport to final
  consumers, and AOT/JIT for accepted cases. Verify guard behavior on
  malformed/raw inputs and use the existing performance and review gates.
- Out of scope: changing overload rules, adding reverse projection
  inference, or revisiting calls that do not use contextual completion.


## Implementation checkpoint

The candidate completes the declared clauses before publishing the call
substitution. Direct, authored provided and requirement calls share the
clause proof completion. Completed receipts are in declaration order so
the plan consumes the exact proof per slot without repeated linear lookup.
A saved projection proof can support an argument and a compatible lexical
premise can prove the whole clause. Keep their identities separate.
An authored requirement refused before the call row exists is authenticated
using the active checking request, lexical owner and exact written call;
the Raw API never grants Source failure.

The fixed pre-change native test exits on the projection-free refusal
assertion. The expanded native test succeeds with the candidate, covering
raw nonpublication, Source refusals of free and static calls, wrong
associated predicate, and an alternate compatible lexical proof.
Candidate check, JIT and AOT passed 11 accepted fixtures including the
four ordinary callable forms and a requirement with a projected where
clause. The three existing bad-clause controls fail with the expected
diagnostics in all three entry points. Scratch traces are in meta
`tmp/otou-native.CL8nkRsi` and `tmp/provided-nested-where.MKhsduHF`.

The distinct operand-checking defect [com-ssla](com-ssla.md) also reproduces
without contextual result completion and belongs to the enclosing
projection-members task. Its split-premise input fails on the prior
adopted compiler and on this candidate. The contextual repair stays open
until final independent review and formal self-host complete.

### Frozen projection evidence

Independent review of `12370bf4` found that the plan kept the proof
of the full clause and dropped the distinct projection proof. The
requirement result reader also discarded its normalization equations.
`contextual_requirement_split_projection.pw` uses two compatible lexical
premises for one trait instance, one proving `Tag` and the other proving
`Item`. The result's projection is also used as the subject of a later
where clause. Its only operand is an ordinary `T`, which isolates this case
from com-ssla. The previous candidate rejects it with a missing required
projection equation. The revised candidate retains both authorities and
the result equations through plan admission, and verifies a replacement
projection proof's scope and equivalence. The accepted fixture prints
42 through both native execution and JIT. The formal run for the
superseded revision (`20261201T104111-self-host-7d473b`) was
deliberately interrupted with its inputs unchanged.

The updated fixture also leaves the result projection abstract under
`T: Output, T#Output.Item: Ready`. The previous checkpoint
`c451cf65` incorrectly compared the replayed abstract term with the
zero sentinel for "no replacement". The plan now requires the retained
projection and its exact proof when the output stays symbolic. The
concrete and symbolic calls print 42 and 43 in AOT and JIT.
Speculative ranking does not accumulate the recipe's normalizations.
Only the selected result consumes them. Focused independent re-review
confirmed the identity check and removal of speculative accumulation.
Formal run `20261201T105107-self-host-0742a4` was interrupted to
measure the corrected candidate instead.

## Resolution

The independently reviewed implementation is `1c999e37`. Its native
test preserves the projection-free and projected refusal assertions and
passes the Raw and authenticated Source contrasts. Both the development
candidate and the exact formal compiler passed 12 accepted and 3 rejected
inputs through check, native and JIT entry points. The two recorded
premises and the still-symbolic receipt reach the final consumer in the
new fixture. The 25 nearby checks have identical status and diagnostics
to `471c8df0`.

Formal self-host `20261201T110321-self-host-388aa4` passed with immutable
inputs, fixed point generation 3 and a median of 8.235400 seconds
(samples 8.681095, 8.235400 and 8.187479). The measured compiler has SHA256
`5ef772d865a7abab957bf31367ece5c6726c51d55ccf2f4f31b82d7cfeb75419`.
Targeted results are recorded in meta
`tmp/otou-formal-controls.URauJGQ0/fixtures.txt`,
`tmp/otou-symbolic-review.XOwaID73/native.txt` and
`tmp/met-y2ec-final/otou-symbolic-comparison.json`. The fixed-point
compiler and std are retained for com-ssla and parent validation, and the
last predecessor candidate is retained until the parent has completed
its benchmark and regression comparisons. The two earlier superseded
diagnostic builds from this task are no longer required.
