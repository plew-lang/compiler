---
id: com-1fq7
status: in_progress
deps: []
links: []
created: 2026-12-07T23:47:58Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-fuo8
tags: [frontend, diagnostics, verification]
---
# Report uncovered cases from the match coverage decision

Spec 11 requires a non-exhaustive match diagnostic to identify uncovered cases. On fixed compiler fcf526b9d, the unchanged reject/nonexhaustive_match fixture omits Color.Blue, but the error only says to cover all variants or add a wildcard. A value-position match omitting the same variant produces that same generic error under check, AOT and demanded ORC. No diagnostic reports Blue. The exhaustive counterpart passes in all three modes. This is a missing source diagnostic detail on already-rejected code.

## Design

Match coverage owns the uncovered cases. Preserve the result with the exact match and resolved scrutinee and hand it to diagnostic consumers. Reuse that decision across declaration recording and the statement/expression paths where the same facts are applicable. Do not compute coverage in the renderer, infer it from text, or add a second deciding authority. Coordinate with com-yeua on source-domain retention and com-lujr on the coverage query input boundary. Language acceptance, pattern expressiveness, reachability warnings and lazy demand semantics are outside this repair.

Use one coverage `Result`. Its failure distinguishes an existing subject
diagnostic from a concrete coverage gap. The recording and verification
entries share the same diagnostic adapter. A checked source request retains
the gap and exact match path, while raw callers receive the diagnostic
without source authority. `com-yeua` consumes that retained refusal via the
existing shared observer. Keep the existing warning contract separate.

Partial-Bool RED confirmed at the pinned carrier in all three modes. Matching
`true` alone refused the program with the generic coverage text and omitted
the missing value `false`. Ordinary rejection fixtures now require the
specific detail for enum, Bool and fallback cases.

Implementation checkpoint. Raw refusals retain the structured gap with no
owned event. The enum gap retains missing variants in declaration order.
The existing `SemanticMatch` carries successful coverage into private
lexical verification with the recorded scrutinee term. Public verification
and concrete body verification still run the applicable check.

Independent review found that the first implementation could reuse a
successful check after caller-owned arm replacement. The raw verifier
fixture reproduced it against `b7cb294c5` and passed after reuse was scoped
to the private lexical verification call. A targeted native evidence probe
passed for repeated failure, changed gap, same-slot Boolean pattern
replacement, and scrutinee identifier replacement. The pinned carrier's
whole-compiler source check passed. The initial isolated build
`20261208T100934-build-ca3131` demonstrated Source classification and the
expected enum and Bool witness through all three CLI modes, plus positive
controls. Final candidate CLI gates, re-review and performance checks are
still required.

## Acceptance Criteria

Use frozen RED controls in check, AOT and ORC for statement/value matches omitting an enum variant and for a partial Bool match. Show a concrete missing case (Blue or the uncovered Boolean value), preserve valid exhaustive matches, empty enum and undemanded ORC behavior, and show that a non-enumerable subject explains the fallback obligation. Verify source identity, existing primary location, retained detail through repeat/return/terminal rendering, shared decision ownership, affected compatibility fixtures and independent review. Existing evidence: fcf526b9d carrier from 20261207T231522-self-host-61311c; reject/nonexhaustive_match.pw; meta scratch tmp/com-yeua-match-trace.CccadH/enum-expression.pw and result.json. See spec/spec/03-expressions/11-control-flow.md (網羅性) and docs/design/body-checking.md section 4.

