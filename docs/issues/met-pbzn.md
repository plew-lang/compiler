---
id: met-pbzn
status: in_progress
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

## Validation checkpoint

The development candidate passed all 15 terminal comparisons on the three
global and two diverging fixtures. Both positive return-owner programs matched
their goldens through linked AOT and ORC. The native authority probe reached
and passed the active Raw, forgery and owner assertions. The Value probe stops
at `@Plew/Syntax.parseItem` before compiler lowering. The separate valid-input
materialization defect is a prerequisite, [met-274w](met-274w.md). Rerun the
registered native profile and candidate comparisons after updating the Syntax
pin, then obtain independent completion review.
