---
id: com-sby0
status: closed
deps: []
links: []
created: 2026-10-25T10:39:43Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-fuo8
tags: [frontend, verification]
---
# Normalize Unit return contracts across source checking and lowering


## Confirmed Review Finding

P2 finding F3, F4 from [com-9hf7](com-9hf7.md).
Production e73a8476, exact candidate073f0375, spec9b3e18d.

**Contract:** spec/04 omitted result equals explicit -> (), ordinary Unit values and permitted Unit fallthrough. Body-checking uses canonical result types, not syntax-shaped tests.

**Actual:** Implicit Unit return of a call/local/block is rejected while named explicit result permits it; closure Unit return also depends on literal shape. Conversely explicit -> () {} named function rejects fallthrough while omitted and closure forms succeed. check/build/run contrasts reproduce both failures.

**Source chain:** `src/Codegen/Verify/Stmt.pw:127-129; Codegen/Verify/Func.pw:76-81; Codegen/Verify/Expr.pw:97-120; Codegen/Check/Return.pw:272-278; Codegen/Resolve/Record.pw:2639; Mid/Build.pw:3501-3515`.

Full minimal source and real outcomes are retained in meta evidence/existing-feature-conformance/source-owner-facts/phase3-specification-rereview.json (source `flow/unit-return-call-implicit.pw`); raw scratch is meta/tmp/phase3-current-rereview/.

An omitted callable result uses one ordinary Unit term per source arena. Body
verification, call recording, and synthesized result representations reuse it.
Authored Unit terms retain their occurrence and structural compatibility checks.
The internal source-declaration control verifies that repeated materialization
leaves the arena size unchanged after the first request.

## F3: Unit Return Values Must Use Semantic Compatibility

An omitted result and explicit `-> ()` denote the same logical result contract.
This valid call-result form currently rejects when the wrapper omits its result:

```plew
fn action() {}
fn wrapper() { return action() }
fn main() { wrapper() }
```

Unit local values and `return { give () }` show the same annotation-dependent
failure. Unit closures reject nonliteral Unit returns too. Literal `return ()`
and an explicitly annotated named wrapper are positive contrasts. Full sources,
check/build/run results and candidate hashes are in the review receipt under
`unit-results.json`, `unit-followup-results.json` and `mode-results.json`.

- [x] F3: omitted/explicit named and closure Unit returns accept compatible
  literal/call/local/block values using saved semantic types, while non-Unit
  returns still reject. Remove the syntax-shaped `exprIsUnit` admission decision.

## F4: Explicit Unit Functions Must Permit Fallthrough

This explicitly Unit-returning function currently rejects with missing return:

```plew
fn action() -> () {}
fn main() { action() }
```

The omitted-result version, an explicit Unit closure and explicit Unit with a
bare return are positive contrasts. Spec/04 expressly permits Unit fallthrough.
The source signature's `hasReturnValue=f.hasRet` and final Mid result/terminator
handling must be normalized too; suppressing only the first error is not enough.
The separate F4 source and real mode outcomes are retained in the same receipt.

- [x] F4: omitted/explicit Unit bodies have equivalent fallthrough behavior and
  valid saved signatures, Mid result destinations/terminators and AOT/JIT output.
  Non-Unit completeness and diverging-body restrictions remain enforced.

Both obligations belong to one canonical callable-result repair. This issue
cannot close with only F3 or F4 fixed; no artificial ordering dependency between
the two is introduced.

## Current candidate controls

On formal candidate `ca8bf2b5f519` from `74a26cbaa`, the omitted-result
call and explicit-result fallthrough defects still reproduce in Check,
Build and Run. A named function with explicit `-> ()` and a bare `return`
passes Check and fails Mid preparation in Build and Run. Treat that example
as a control across the same result contract. Record currently sets the
named body's `hasReturnValue` from the written annotation, and Mid reads
that flag to create a result place before lowering a bare return.

The two existing non-Unit bare-return fixtures reject in all three modes with
an Unclassified failure. Preserve the intended distinct rejection and have
the source result checker retain its domain for com-yeua. The return's
enclosing invocation is already handled by met-pbzn; this case checks what
that invocation requires from the return.
[Candidate baseline](../../../evidence/existing-feature-conformance/source-owner-facts/unit-result-contract-baseline-dec07.json).

## Required Finite End State

Use one logical callable result contract for named/closure omitted/explicit Unit. Perform value compatibility by saved semantic types, normalize body signature and Mid return destination/fallthrough accordingly. Close F3 and F4 together; adding an AST exemption or only suppressing the first verifier error is insufficient.

The regression scenarios cover literal, call, local and block Unit results,
explicit bare returns, and fallthrough in named and closure bodies. Check,
Build and Run must agree, with output confirming evaluation of returned Unit
expressions. Preserve non-Unit return and fallthrough rejection, declared
divergence, contextual closure results, generic return instantiation and the
existing async payload boundary. Source result checking consumes the lexical
result type. Record retains the result contract in the body signature and
Mid uses that admission for return storage and fallthrough.

The independent review reproduced a generic closure whose `T` result
becomes Unit in a concrete instance. Its parametric Mid still returns a
value, while the finalized closure ABI returns void. Keep evaluation and
the checked return operand in Mid. At emission, the physical void ABI
accepts that return only for the verified Unit result. The execution
control covers both Unit and I64 instantiations and observes the closure
body's side effects in both.

### Candidate verification

The independent reviewer accepted the scoped implementation at `eef08d434`.
The exact development candidate passed Check, linked AOT and ORC for the
combined Unit fixture and the independent generic closure controls. A private
frontend profile also verifies that the missing-result refusal keeps its
source authority across retry, while the direct raw request retains an
unclassified diagnostic. The final `8a99514c6` standard build and fixed point
passed at 8.362624 seconds. Its ordinary suite passed the new Unit combination
and the term reuse control. Three return refusals now carry the expected source
classification, with no additional fixture failures.
[Candidate verification](../../../evidence/existing-feature-conformance/source-owner-facts/unit-return-increment-dec07.json).

Close producer -> saved/publication -> explicit instance -> actual final reader, and remove the superseded semantic decision/writer rather than add a late verifier-only patch. Preserve existing positive and rejecting contracts. Verify decisive new controls and affected modes, then independently review this task and affected area. Final G2a/G2b/G3 remain mandatory, separately owned; no gate, verifier, existing expected output or [approved formal-performance condition](../../../agents/validation.md#自己コンパイル性能基準) may be weakened. No new language meaning is required or authorized by this finding.

## Shared Candidate Matching Interaction

The met-g53w intermediate independent review identified a related Unit argument
boundary during extraction of the shared candidate-local matcher. Canonical Unit
may be term0, while typeCompatibility(0,0) reports Unresolved. A Bool/Unit same-label
overload group with choose(value: ()) (and a Unit local) can therefore leave the
Unit candidate selector-only instead of fully applicable. Check free, method and
trait entries and both declaration orders with this repair. The previous method
matcher skipped expected0; preserve neither that blind acceptance nor a matcher-only
literal exception. Distinguish known Unit from absent type information at the
semantic compatibility boundary, and verify final argument/return use. This is a
reviewed affected boundary, not yet a newly reproduced independent issue or a
claim that met-g53w/this task is complete.

The final Bool/Unit contrasts passed Check, linked AOT and ORC for free
functions, inherent methods, and generic trait requirements in both
declaration orders. Literal, local and call-derived Unit all selected the
correct overload. Independent final review accepted this finite repair after
checking exact fixtures and receipts. The parent retains its whole-project
verification obligations.
[Final reconciliation](../../../evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json).
