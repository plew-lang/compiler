---
id: met-pbzn
status: closed
deps: [met-274w]
links: []
created: 2026-12-07T01:26:41Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-yeua
tags: [frontend, diagnostics]
---
# Retain authored return target refusals

## Contract and RED

[Spec 11](../../../spec/spec/03-expressions/11-control-flow.md) gives a
return statement its enclosing source invocation. [com-nr7y](com-nr7y.md)
already repairs the semantic rejection from a global initializer. The
[diagnostic design](../design/diagnostics.md) requires the canonical transfer
producer to retain its owned refusal through eager and lazy consumers.

Formal candidate `871cd9c1f32a` returns the expected rejection text with
status 1 and Unclassified in all nine Check/AOT/ORC rows of
`global_initializer_return_{branch,covered,loop}`. At the same selector,
diverging-body returns currently create Source before testing the origin.

## Scope and completion

- Retain the genuine authored return's target refusal, whether the source
  owner is global or declared diverging. Keep the two diagnostic meanings and
  sites, no transfer/statement success after failure, and legitimate closure
  returns and ordinary return targets.
- Reuse the common source-control ancestry and retained-cause observer.
  Preserve exact lower origin, session, source owner, statement and shape
  through request retries and drain. Raw and foreign/unproved calls cannot
  obtain Source authority. Earlier errors and malformed metadata propagate
  with their original classification.
- Verify Syntax and Value paths, invalid owner and synthetic controls,
  covered/nested returns, established Check/AOT/ORC and unrequested body
  behavior. Independently review. Aggregate testing remains with com-yeua.

## Verification

The fixed `4b4508d2f` source passed the registered native `call-inference`
profile with the Value adapter from [met-274w](met-274w.md), including repeated
requests and drain. Independent review found gaps when an authored return was
reshaped or transplanted before a refusal could be issued. Lower now retains
the original shape and invocation, and the producer also verifies the
closure's declaration scope against the active request root. The negative
controls fail on the older candidates and pass on the fixed source.

The development CLI matched all 15 Check/AOT/ORC comparisons, including
14 Source refusals and one unrequested ORC body. Both positive programs
matched their goldens through linked AOT and ORC.
[Verification evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/return-target-refusal-verification.json).
