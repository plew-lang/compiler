---
id: com-9r08
status: open
deps: [com-604k]
links: []
created: 2026-12-03T09:40:32Z
type: task
priority: 3
assignee: Koji Murata
parent: com-8ec0
tags: [verification, driver, frontend]
---
# Design test declaration collection and failure reporting

## Start boundary

Start after [current-feature integration](com-604k.md), including the
Phase Five merge to main, and after the already scheduled first
[post-merge copy-suppression block](com-9rt3.md#implementation-timing).
Select this as an early language feature on that baseline. Test discovery,
body checking, generated entry points and failure transport span the
frontend and driver/runtime boundaries undergoing conformance work. The
existing internal harness can cover the current repairs
([com-lyhi](com-lyhi.md), [com-fctp](com-fctp.md)) while those boundaries
settle.

## Design deliverable

Extend the [Verification design](../design/verification.md#specified-language-level-tests)
with the path from shared Syntax declarations through selected-target
collection, ordinary body checking, execution and the runner's result.
Define when test bodies enter checking, how test identity and locations
survive the handoffs, how entry points are formed and excluded from
production, and how structured `expect` failures reach the runner while
ordinary `assert` and `panic` retain their semantics. Clarify target and
dependency collection boundaries against the existing specification.

Include worked controls for module-root and unnamed-impl tests, same-module
private access from a part, cross-module private rejection, unreferenced
test discovery, a failed test followed by a passing test, and production
equivalence. Choose one existing private Frontend group for the first
end-to-end implementation control. Preserve the external rejection,
diagnostic, codegen and sanitizer-detection fixtures.

Implementation belongs to [com-8ec0](com-8ec0.md). This task closes after
independent review of the design and confirmation of any necessary
user-visible decisions. Any incremental implementation tickets should
follow the resulting handoffs. Broader fixture migration, async and doc
tests are outside this design increment.
