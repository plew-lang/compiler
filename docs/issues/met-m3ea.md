---
id: met-m3ea
status: closed
deps: []
links: []
created: 2026-12-06T13:34:40Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-yeua
tags: [frontend, diagnostics]
---
# Keep raw callable overlap diagnostics unclassified

## Contract and RED

[Declaration admission](../design/name-lookup.md#shared-overload-declaration-admission)
owns the common conflict decision. [Diagnostics](../design/diagnostics.md)
allows a rejection to claim Source when the owned compilation made that decision.
The existing regular-callable overlap branch instead hard-codes Source before
distinguishing owned declaration admission from Raw registration and rechecking.

A native program compiled with `6f7a5ab4747d` against current compiler sources
calls both `analyzeFrontendForRequests` and `openFrontendForRequests` on two
`fn collide(value: I64) {}` declarations. Both report the same qualified
overlap reason and Source. Caller-owned Raw must report Unclassified.

## Completion and scope

- Thread the existing declaration origin to the regular overload conflict
  producer. Keep the public insertion API and public recheck Raw and cover the
  common conflict path through each. Owned eager and lazy admission retain
  Source. Preserve the original diagnostic, site, and complete-overlap result.
- Verify ordinary overlap and omitted-default overlap, a disjoint overload
  success, and unchanged non-overlap/analysis failures. Obtain independent review.
- Exclude the independent ABI symbol-collision and trait-provided projection
  decisions. No change to overload semantics, input fields, or the common
  conflict solver. The parent owns the aggregate gate.

## Closure evidence

Resolved at `9d16680e9` with [verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/ordinary-callable-overlap-verification.json).
The independent review confirmed owning eager/lazy and all three Raw entries,
15 rejection comparisons, linked AOT and ORC output, and no extra successful-path
traversal or allocation. The standard-stack signal for the structural-analysis
limit reproduces in both same-flag O0 candidates. Both report the same limit at
32 MiB across Check/AOT/ORC. The parent retains the formal compiler's
default-stack check. The separate source-versus-external name mismatch is
[met-vdv1](met-vdv1.md).

