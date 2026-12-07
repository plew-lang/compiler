---
id: com-cpi4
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
# Preserve compiler callback refusal before checking success payload

## Existing authority and finite increment

This is a finite implementation increment under [met-k7ks](met-k7ks.md), not a competing diagnostic owner. Origin: [com-6lza](com-6lza.md), [bounded source evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json), and [dependency review](../../../evidence/compiler-failure-audit/correction-owner-adoption-review.json).

## Scope and guarantee

native/llvm_backend.cpp consumeModule callback status versus output-pair validation. Handle legitimate failed callback status and its owned cause before interpreting missing output as malformed success; retain module/context disposal and zero/success/malformed pair distinctions.

Finding aliases: CALLBACK-CAUSE-SHADOW.

## Scenarios and completion

Register and invoke a genuinely deferred body. Check successful preparation,
nonzero callback status with no output and with a transferred pair, and
malformed successful output. A failed callback enters the terminal failure
path after adopting any transferred handles, before validation or publication.
Check the real Plew run diagnostic and native ownership controls separately.

Use meaningful lower-API RED for the named cause-reduction branch with valid success, intended source refusal, non-source/internal/limit refusal where the entry contract admits it, and malformed raw validator input separately. Test conversion, retained failure/re-request and final consumer; native scope additionally requires owned-output cleanup controls. Preserve diagnostic precedence and original provenance when available; do not fabricate source precision. Reconcile all applicable cases, run affected checks and obtain independent review. Saved static evidence is not execution/GREEN.

Native RED on the pre-fix backend displayed `missing module/context pair` after
the refused callback. The repaired callback tests pass with LLVM20 and with
LLVM22 ASan/LSan. They cover success with a valid pair, failure with no output,
failure with an owned pair containing invalid IR, failure with only a context,
and success with missing output. Test observers record module then context
destruction before terminal exit. The true source-run refusal retains the
authored diagnostic and ends with the callback failure rather than a
success-payload validation error.

The fixed `8a99514c6` standard suite passed native ORC compilation, both
watchdog controls, and the layout, callback and disposal tests. Final
independent review approved closure. [Scoped evidence](../../../evidence/compiler-failure-audit/orc-callback-refusal-dec07.json)
and [standard reconciliation](../../../evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json).

## Excluded

No universal rich error object, new stable code taxonomy, wholesale panic conversion, CLI/ABI policy change, hidden semantic reselection, surviving-host recovery or unrelated diagnostic-family migration. Other met-k7ks work does not become a prerequisite of this finite increment.
