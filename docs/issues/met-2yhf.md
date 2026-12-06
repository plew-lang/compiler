---
id: met-2yhf
status: closed
deps: [met-wxn1]
links: []
created: 2026-11-27T15:58:48Z
type: task
priority: 1
assignee: Koji Murata
parent: met-o5z0
tags: [frontend, generics, diagnostics, verification]
---
# Carry resolved projection refusals through owned request lifetimes

Contract: spec08 inherited associated-member uniqueness and docs/design/types-and-evidence.md#associated-member-selection. Read parent met-o5z0 before work. No new source semantics or main/seed/carrier promotion. Preserve candidate identity separately from conformance evidence paths. TDD and independent final review are required; parent certification remains separate.

Consume the common resolver and retained publication result once for Missing/Ambiguous refusals. Replace ProjectionMembers/SourceTypeUseAdmission's declaration-local Boolean authority. Raw public type:/ref: compatibility stays non-Source. Use internally captured SourceTypeUseFailureEvidence plus the original query outcome/occurrence/root/frontier to interpret only an actual owned request; never rerun lookup to classify and never accept an externally supplied failure as Source authority.

Preserve actual authored location (including aliases), failed-builder provenance, signature versus demanded/unrequested body boundaries, same-session cache/retry/drain, eager/whole/session/terminal consumers and no failure insertion into success caches. Cover forged/foreign/member/root/arguments/outcome changes, malformed/unready/limit distinctions and retained diagnostic lifetime. Owned callable signatures reject an absent exact conformance during admission. [com-wr60](com-wr60.md) tracks the required dedicated test for the downstream Raw refusal.

Fresh focused positives/refusals/Raw/native/session controls and gen plus current same-source cost assessment precede parent independent certification. Parent met-o5z0 reconciles all child guarantees and required aggregate gates; this child does not certify com-yeua or stage3.

## Entry checks

Start at the qualified projection path, which already saves its query before
registration. On the frozen `8e40eff8c335` carrier, `T#Child.Item` in a
diamond reaching `Parent[I64]` and `Parent[Bool]` gets the same missing
diagnostic as `T#Child.Unknown`. The corresponding `T.Item` gives an
ambiguity diagnostic and `T#Parent[I64].Item` accepts. Keep these four
outcomes distinct in public and Raw controls. Take the qualified refusal
from that saved outcome, through the occurrence and failed event to the
eager and session consumers. A previously checked shared term cannot serve
as acceptance for an unchecked authored occurrence.

The short and lexical Lower adapters also need an ownership check. They
currently turn failed selection into a diagnostic before publishing a type
use, so a source mark made there does not prove a completed declaration or
a requested body owns it. The frozen carrier rejects the short spelling
in an unrequested generic body even in ORC with an empty `main`; the
qualified spelling in the otherwise identical body rejects in Check and
allows the empty `main` in ORC. Exercise this timing in Syntax and Value,
and confirm that a demanded body rejects the same recorded outcome.
Preserve the failed operation and exact query with its source
boundary; do not invent a declaring trait, project an unselected output, or
shape the semantic result around whichever diagnostic text is already used.

## Qualified-path checkpoint

The `46737a6b0b0a` RED and the qualified development candidate exercise
the same public ambiguity fixture. The development candidate reports
ambiguity in Check and ORC while the genuinely missing member still gets
its existing diagnostic. The explicit parent selection succeeds, and
unrequested qualified body annotations remain dormant in ORC.
The private native harness verifies the Source/Raw split, aliases, owned
retry, foreign/forged diagnostics, and that a checked shared term cannot
mask the captured ambiguous occurrence. The declaration-local Boolean
no longer makes the Source decision. Short and lexical Lower refusals
still require the same saved-output ownership through body demand.

## Short and lexical checkpoint

Lower retains a failed short or lexical query with the authored receiver,
member and recipes, with no selected trait instance. Declaration and body
admission consume that retained outcome at their valid check frontiers.
The old carrier rejects the short fixture while opening an empty-main
session. The development candidate opens the session and runs the empty
main. Whole checking and an actual ORC call requesting the generic body
reject the original projection. Missing, ambiguous, nested and lexical
body controls preserve the demand boundary. Declaration controls
including projected where subjects and output conditions still reject.

The native tests cover the Value AST body via `lowerFuncDecl`, the Source
session through its terminal consumer, and exact owner validation. The
qualified ambiguity receipt rejects a modified positional root, candidate
identity or outcome under the same diagnostic token.

## Resolution

Resolved in `771a4e25f`. The uninstrumented fixed-point candidate passes
all 69 rows with linked AOT, both native ownership/session profiles, and
gen. The final independent reviewer checked the frozen inputs and
reran nine exact CLI controls and both native probes. Demanded short
projection rejects at its authored site. Unrequested short, nested,
lexical and missing projections remain dormant in ORC.

Formal median 8.222688 s (preceding 8.247156 s); eight balanced warm
same-source pairs show a median difference of -0.037662 s with
byte-identical LLVM. No measured regression. [Verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/projection-refusal-verification.json).
The parent reconciles the complete ordinary suite.


