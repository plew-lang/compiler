---
id: com-ml4t
status: open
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
