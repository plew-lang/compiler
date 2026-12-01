---
id: met-8b8w
status: open
deps: [com-7aaj, com-qadp, com-k4c9, com-mt7l, com-uy99, com-ijru]
links: []
created: 2026-10-21T15:41:34Z
type: task
priority: 2
assignee: Koji Murata
parent: com-vy62
tags: [frontend, driver, verification]
---
# Close current gen handoffs without introducing macro-role syntax

## Scope and Boundary

Current-feature implementation/verification split from [com-vy62](com-vy62.md) for [com-604k](com-604k.md), after the independent phase-one review [met-8jd4](met-8jd4.md). Source inspection input: compiler `cf2cc2ef`, spec `1e0c4d0`, Syntax `00f740e1`. The current implementation provides ordinary `Derive`/`ParameterizedDerive` traits and trait-based providers; new `macro X as ...` declarations, host-only `macrointerface`, macro-role registration/visibility and migration of standard providers to that public form are absent and remain in the parent. Introducing them is not a completion condition of this child.

This is an explicitly bounded migration step, not adoption of the legacy runtime-trait provider model as the final design. Its completion does not establish the adopted macro-role contract or close com-vy62. Preserve ordinary trait/conformance semantics and source visibility; do not create compiler-only name exceptions to simulate the future role model.

The [root-owned use contract](../design/sources-and-modules.md#root-owned-use-bindings) applies to target output as to every ordinary part. Target output must omit `use`/`pub use`; consumer roots explicitly supply documented support bindings. The corresponding current provider/consumer migration is owned by [com-w4c2](com-w4c2.md), while this task preserves normal generated-part admission without hoisting or a macro exception. Host provider/harness imports remain in their own module roots. This does not add new macro-role syntax to either task.

## Existing Producer to Final Consumer

One finite generation-before-conformance regression control:

```plew
use @Std/Core only { Eq }

@[Eq]
struct Leaf { pub val number: I64 }
pub impl Leaf { factory }

trait Child: Eq {}
impl Leaf as Child {}

fn main() {}
```

`--gen` refuses the unrelated application impl with `supertrait not satisfied`
on both `ac935348` and `5fd83f68`. If Eq is generated from the same annotated
declaration without the application impl, checking the unchanged original
file with that generated part succeeds. This is an instance of step 1's
generation-before-conformance guarantee. The generation loader enters
ordinary nominal admission before constructing the macro host program.

Use three end-to-end increments under the current admitted provider forms:

1. Preserve bare versus parenthesized directive form, including empty parentheses, from parsing/recording to configuration construction and selected existing provider call. Move source-slice/range decoding to the provider's selected library-owned String-to-String handoff, then check the returned generated source normally. Internal adapters may realize this existing boundary; no new public authoring syntax or fake macro-role proof is required. Preserve annotated-item AST availability without requiring the not-yet-generated target conformance.
2. Retain selected provider declaration/package/configuration identity and partition incompatible provider graphs into isolated host units. Execute compatible-unit invocations with common state and source order; transport one private framed String result per invocation, separating incidental prints/diagnostics. The runner alone assembles and publishes the target. Do not transport nominal AST values across host-version boundaries.
3. Produce recorded-input receipts from the selected current provider/source/configuration graph and consume them at ordinary generated-part admission. Reject missing/stale output and incomplete/failed publication; preserve committed-output cold checkout and the approved Go-style external-input limits. Future macro-role facts must not be fabricated in a receipt or inferred as implemented from this current-form result.

## Removal and Verification

Remove argument-count-only form selection, compiler-owned AST decoding on migrated handoffs, stdout-as-result ambiguity and file-existence-only generated-output admission for the affected current routes. Preserve ordinary construction/visibility and target-source checking. Host-unit/provider identity must be fixed before framing/receipt publication; internal increments own those producers instead of waiting on an unspecified new role feature.

Use valid bare/configured/empty-parenthesized current providers, original spans, incidental print, compatible-unit state, incompatible Syntax graphs, invocation order, partial failure/no publication and fresh/stale/missing receipt controls. Exercise gen then ordinary check/build/run admission, with standard gen/dependency/normal/sanitizer/fixed-point/performance gates as applicable at milestones. Use the [current formal performance bound](../../../agents/validation.md#自己コンパイル性能基準).

No compiler/test/performance execution was performed while splitting this scope. Close only with actual revision/scope, final-consumer evidence and replaced-path removal. Retain new macro public-form work in the parent; a current-form receipt/handoff is not proof of that future declaration/role implementation.

## Test Audit Evidence

Scoped audit at compiler test/source baseline `9665094d` is saved in
[review dispositions](../../../evidence/test-audit/scoped-reviews/disposition.json).
Driver findings 4/6 identify invalid legacy provider shape in privatefield and
missing same-provider state / bare-versus-empty-parenthesized controls. These
are evidence for this existing scope, not new macro-role syntax or audit closure
prerequisites. Recover original private-access intent under ordinary factory
visibility; do not preserve obsolete blanket private-field rejection by accident.

## Scoped Audit Intake com-vr57

The [scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-frontend-services.json) assigns exact required input-authority repair subsets to this admission contract: com-7aaj. Their real prerequisites block this scope until the finite repairs and applicable independent controls pass. Preserve every source/physical/diagnostic role identified there; a primary assignment does not erase another required consumer. This is adopted assignment, not repaired product or area re-admission.

## Scoped Audit Intake com-4sg9

The [scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/api-selected-instances.json) assigns exact required input-authority repair subsets to this admission contract: com-qadp. Their real prerequisites block this scope until the finite repairs and applicable independent controls pass. Preserve every source/physical/diagnostic role identified there; a primary assignment does not erase another required consumer. This is adopted assignment, not repaired product or area re-admission.

## Scoped Test Audit Intake com-ti5b

The [exact scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/test-dispositions-001-033.json) retains each original row, primary/secondary role, correction and current/excluded boundary. Required original row ordinal(s): 15.

Row15: Exactly the immutable original row findings/qualifiers and receiving task current-feature subset; retain all originals and per-finding corrections. Current provider handoff/private-field ordinary-visibility controls belong to met-8b8w. Parent com-vy62 retains absent macro-role syntax. Preserve all bare/parenthesized/provider/shared-state intent without a compiler visibility exception. Required admission: com-604k.

Preserve the original finite contract and meaningful controls; intake does not choose unresolved source semantics, implement new APIs, certify product GREEN or close a mixed future/optional parent. Required repair/investigation must finish before its affected admission; classification closure cannot bypass it.

## Test Admission Intake com-ti5b

The [exact scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/test-dispositions-001-033.json) installs required finite repair/investigation prerequisites at this actual admission: com-mt7l (row2), com-k4c9 (row3). Retain each row qualifier and secondary domain. Validators must be repaired before relying on their affected result; source/expectation questions close with the corresponding area. Manual tools, unsupported shapes and optional scopes do not become unrelated standard-gate prerequisites. Assignment is not product repair or area completion.

## Scoped Test Audit Intake com-5azh

The [exact scoped outcome](../../../evidence/existing-feature-conformance/audit-intake/test-dispositions-067-098.json) retains each original row, primary/secondary role, correction and current/excluded boundary. Required original row ordinal(s): 80.

Row80: Retain all30 source/provider and25 generation role qualifications. v1wa/w4c2 closed repairs preserved; met-2t3l/k4c9 qualified scopes separate, lm8j optional. No new formal macro permission. Current trait-provider directive/library handoff, compatible isolated host units/common state, private framing and receipts/admission belong to met-8b8w. Public macro/macrointerface role family remains future com-vy62. Required admission: com-604k.

Preserve the original finite contract and meaningful controls; intake does not choose unresolved source semantics, implement new APIs, certify product GREEN or close a mixed future/optional parent. Required repair/investigation must finish before its affected admission; classification closure cannot bypass it.

## Failure Audit Intake com-6lza

- `DEV-GEN-PUBLICATION`: DEVELOPMENT-GEN-PUBLICATION, driver-publication gen. met-8b8w steps2-3 and Removal explicitly own runner publication, failed/incomplete output and ordinary generated-part receipt admission for current provider forms.

Exact source scopes, controls and exclusions: [finite evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json). Actual accepted admission edges: [dependency adoption](../../../evidence/compiler-failure-audit/dependency-adoption.json). Preserve this task's existing finite scope; audit intake is not repair, GREEN or permission to adopt unresolved panic/CLI policy.

## Frontend and Syntax Failure Audit Intake com-6lza

- `GEN-PIPELINE`: Explicit existing met-8b8w three increments and removal criteria cover this behavior; already adopted DEV-GEN-PUBLICATION same owner no duplicate.

Exact scopes/scenarios/exclusions are in [finite intake](../../../evidence/compiler-failure-audit/frontend-syntax-owner-candidates.json); adopted paths are in [assignment](../../../evidence/compiler-failure-audit/frontend-syntax-owner-adoption.json). Preserve existing owner scope and unresolved policy boundaries. This is audit intake, not product completion.
