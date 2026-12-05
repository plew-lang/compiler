---
id: com-ml4t
status: closed
deps: [com-hwri, com-ce92]
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [frontend, diagnostics]
---
# Remove newtype syntax and frontend admission

Remove parsing, keyword handling, shared Syntax raw/materialized AST and builders, compiler source declaration admission, and generated/part intake for `newtype`. Coordinate the Syntax package revision, exact compiler dependency pin and lockfile with compiler API callers. Verify the published pin in a clean checkout or cold cache independently of local path overrides. Check linked macros and in-workspace consumers of the removed Syntax API.

## Acceptance Criteria

Old declarations reject in the shared parser and compiler entry points, including `check`, `build`, `run`, and generated/part input where applicable, without reaching internal failure. Surviving syntax/materialization and nearby declaration/identifier controls pass under the updated pin. Any temporarily unreachable compiler-only machinery is removed by the dedicated downstream task.

## Shared parse publication

The former public spelling newly reaches the ordinary invalid-public-declaration syntax branch. Its recovery candidate may hold an absent declaration ID. Emit the original syntax failure without publishing that candidate to the direct root range or materializing it through the value AST entry. Exercise malformed `pub` generally and keep successful roots preceding a failure reachable.

Delete the former inherited-declaration probe in the qualified callable harness together with its obsolete fixture; retain the ordinary associated and instance probes. Mid adapter execution and its harness registration are removed in [com-nutc](com-nutc.md).

## Verification

[Cold-cache and parser receipts](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-parser-removal.json) cover signed Syntax `0.1.11-dev.33`, compiler exact pin and lock, standard build and macro generation with immutable inputs, 12 Source refusals through check/AOT/ORC, 23 Syntax tests with six additional modes, and 102 qualified callable controls. The independent probe exercised source offsets, malformed/preserved roots, append into an existing file, materialization and macro fallback on the candidate. No required findings remain. The compiler-only semantic and executable paths are assigned to com-nutc.
