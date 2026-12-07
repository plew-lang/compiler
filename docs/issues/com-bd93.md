---
id: com-bd93
status: closed
deps: []
links: []
created: 2026-11-02T21:39:10Z
type: bug
priority: 2
assignee: Koji Murata
parent: met-k7ks
tags: [diagnostics, verification]
---
# Preserve declaration and source preparation failure causes

## Existing authority and finite increment

This is a finite implementation increment under [met-k7ks](met-k7ks.md), not a competing diagnostic owner. Origin: [com-6lza](com-6lza.md), [bounded source evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json), and [dependency review](../../../evidence/compiler-failure-audit/correction-owner-adoption-review.json).

## Scope and guarantee

DeclarationProgram.declarationProgramDiagnostic and PreparedProgram.programPreparationDiagnostic: preserve original producer domain, owned location/context and exact failed request through returning conversion/cache/final reporting. Do not replace available concrete source or internal/limit cause by generic outer error.

Finding aliases: DECLARATION-DOMAIN-LOSS, PREPARATION-DOMAIN-LOSS, SERVICE-DOMAIN-LOSS provenance subset.

## Scenarios and completion

Use meaningful lower-API RED for the named cause-reduction branch with valid success, intended source refusal, non-source/internal/limit refusal where the entry contract admits it, and malformed raw validator input separately. Test conversion, retained failure/re-request and final consumer; native scope additionally requires owned-output cleanup controls. Preserve diagnostic precedence and original provenance when available; do not fabricate source precision. Reconcile all applicable cases, run affected checks and obtain independent review. Saved static evidence is not execution/GREEN.

Both adapters receive closed Mid error variants. Projection must forward
embedded diagnostics intact and distinguish the stage and concrete variant
for errors without a diagnostic. Such errors cannot acquire Source authority
through rendering. Cover declaration construction, declaration verification,
executable instance readiness, and each of instantiation, access, and final
verification. Check foreign or unavailable instance coordinates at this
conversion boundary, without guessing a source location.

The producer attaches a source location to the failed request before it leaves
its session. Numeric body IDs remain useful request context and are not source
provenance. Closure failures use the selected closure's expression span.
Verification failures retain their producing phase and block/local coordinates.
An authorized declaration access conflict retains the authored call span and
terminator. Raw failures have no source location unless they carry an already
owned diagnostic or site.

## Evidence and open checks

- Base `42e698d94`: the returning API regression aborts with
  `declaration construction causes collapsed`.
- Increment `e12d8d30e`: scoped four-case suite passed. Independent review
  reproduced a foreign ID acquiring a location and identified lost closure
  origins and verifier/call coordinates. A separate raw in-range body test
  reproduces the location error on that increment.
- `681cf398f` fixed the origins. Its review found that inline origin storage
  enlarged the lowered executable/declaration error alternatives to 112/104 B.
  Failure-only storage reduces the same LLVM types to 24/40 B, compared with
  56/56 B before inline origin storage. This is a layout comparison.
- The [scoped receipt](../../../evidence/compiler-failure-audit/mid-diagnostic-provenance-dec07.json)
  covers wrong-session presentation, cached declaration and executable failures
  after draining warnings, 13 Check/AOT/ORC consumer cases, and native cleanup.
  Independent re-review accepted the product candidate `56775fca4`.
- Independent final review accepted the fixed `8a99514c6` build, both
  retained warning-drain paths and final reporting. The standard suite had
  no new fixture failures and kept the existing diagnostics. The sole
  additional static verification assertion passed after its test-only update.
  [Final reconciliation](../../../evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json).

## Excluded

No universal rich error object, new stable code taxonomy, wholesale panic conversion, CLI/ABI policy change, hidden semantic reselection, surviving-host recovery or unrelated diagnostic-family migration. Other met-k7ks work does not become a prerequisite of this finite increment.
