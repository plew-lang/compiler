---
id: com-2qz9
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
# Preserve original causes across Mid owner and instantiation failures

## Existing authority and finite increment

This is a finite implementation increment under [met-k7ks](met-k7ks.md), not a competing diagnostic owner. Origin: [com-6lza](com-6lza.md), [bounded source evidence](../../../evidence/compiler-failure-audit/correction-owner-candidates.json), and [dependency review](../../../evidence/compiler-failure-audit/correction-owner-adoption-review.json).

## Scope and guarantee

Mid/Build midAccessOwner and buildMidBlockInto; Mid/Instantiate selected signature/targetError and secondary slots; Mid/Verify preparedDeclarationMatch. Preserve the existing original cause through owner translation, block failure, rewrite and final preparation consumer. Valid no-continuation/absent/validator outcomes stay distinct.

Finding aliases: MID-ACCESS-OWNER-CAUSE-LOSS, MID-BLOCK-ERROR-CAUSE-OVERWRITE, MID-INSTANTIATION-CAUSE-REDUCTION, MID-DECLARATION-MATCH-CAUSE-REDUCTION.

## Scenarios and completion

Use meaningful lower-API RED for the named cause-reduction branch with valid success, intended source refusal, non-source/internal/limit refusal where the entry contract admits it, and malformed raw validator input separately. Test conversion, retained failure/re-request and final consumer; native scope additionally requires owned-output cleanup controls. Preserve diagnostic precedence and original provenance when available; do not fabricate source precision. Reconcile all applicable cases, run affected checks and obtain independent review. Saved static evidence is not execution/GREEN.

The first instantiation control uses an otherwise reachable final-call row
with a missing closure source operation. The pre-fix materializer returns a
passing error. It must retain the original non-Source frontend diagnostic.
The same selected-signature boundary must forward an interface signature
diagnostic unchanged. Keep malformed raw receiver/argument passing distinct
from those two lower-level queries.

## Targeted verification

Using the fixed-point carrier for `4cdb00a6f`, the linked internal controls
reproduced the lost closure and interface evidence, invalid try conversion,
value-block child transfer, and declaration pattern lookup diagnostics before
their respective fixes. The latter control requests ownership twice and
compares the original message and location through the diagnostic renderer.
`source_transfer_targets` retains the prepared branch facts, replaces its
raw return with a mismatched transfer, and compares the child diagnostic
after running the shared value-block builder.

The access owner uses the same fallible semantic-term read contract as other
Mid consumers. Published source snapshots drop tentative expression rows,
so the named identifier path was checked with ordinary and nested access
controls. No reachable published identifier yielding a distinct frontend
diagnostic was demonstrated. An absent owner remains a separate outcome.

Exact call instantiation controls and positive `try`/`for` cases passed at
`a5720ea1e`. Field-root, inout and nested-index accesses, source transfer
targets, declaration ownership and valid enum destructuring passed with
`743c27af9`'s production inputs. The added interface control passed with
`3e3803bdb`'s selected call implementation.

## Independent review and response

Review of `3e3803bdb` confirmed the reachable repairs and found that a
failed argument projection could still lose its cause inside Mid's rewrite.
The same failure-slot overwrite could occur in type recipes, for payloads,
enum destructuring and await. The public materialization RED exited 134 at
the assertion for the lost projection failure. `30f62e10d` gives all writes to
that slot one first-failure rule. The isolated bad recipe retains its distinct
failure. Linked controls passed for body type results, await, for, try, enum
destructuring and call instantiation. The call test also verifies a raw
receiver mismatch and checks the producer's message, location, severity and
class through the preparation diagnostic adapter. Independent re-review of
`30f62e10d` accepted the first-failure rule and the targeted controls. The
separate zero-handle refusal boundary remains with [com-sozp](com-sozp.md).

Review flagged possible ownership cost from widening the verifier's result.
The same source layout probe shows `MidVerification` expanding from 24 to
32 bytes and acquiring retain glue on ARM64. In an optimized verification
loop the paired per-process CPU median grew by 12.55 ms from a 308 ms
baseline. `8a99514c6` restores the 24-byte structural result and retains
the owned diagnostic in the declaration match lookup failure. The actual
declaration renderer returns the original diagnostic. Targeted native
verification and independent re-review passed. On the common flow-retaining
control, the final candidate's paired CPU difference versus the original
was +0.11 ms on a 204.11 ms baseline, and −2.49 ms versus the widened
version. This probe is switch-heavy.
[Measurement and layout](../../../evidence/compiler-failure-audit/mid-verification-cost-dec07.json).

The fixed `8a99514c6` build and self-host passed at 8.362624 seconds.
Normal validation executed 3,346 fixture cases, with zero new failures
and 229 unchanged prior failures. The internal architecture test still
named the old error type and direct verifier call. Its test-only update
at `0e30029f2` checks the same typed admission and shared verifier with the
current interfaces and passed independently on the same compiler. A
third-party review accepted the product and exact gate retest for this
finite closure. [Final reconciliation](../../../evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json).

## Excluded

No universal rich error object, new stable code taxonomy, wholesale panic conversion, CLI/ABI policy change, hidden semantic reselection, surviving-host recovery or unrelated diagnostic-family migration. Other met-k7ks work does not become a prerequisite of this finite increment.
