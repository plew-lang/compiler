---
id: com-isam
status: open
deps: [com-385s, com-hfwv, com-n6qd, com-qomc]
links: [com-4k31, com-3jtd, com-gewn, com-9ovy]
created: 2026-12-05T06:17:53Z
type: epic
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics, mid, backend]
---
# Remove the newtype language feature

Remove `newtype` in full as an explicitly approved stage-three scope change. The language decision is in the [spec repository](../../../spec/decisions/remove-newtype.md). No replacement syntax, implicit conversion, or unrelated frontend repair is included. Coordinate the specification, shared Syntax package, compiler, and tests.

## Acceptance Criteria

Complete the child tasks through final reconciliation. Retire `newtype`-only paths and obligations, preserve ordinary nominal `Self`, trait/conformance/view, factory, cast, ownership, and adapter guarantees, and validate a pinned combined candidate before resuming com-yo50.

## Scope transitions

- [com-yo50](com-yo50.md) resumes with ordinary nominal `Self`, including projections reached through trait inheritance. Its `newtype` control becomes part of the removed surface.
- [com-hfwv](com-hfwv.md), [com-n6qd](com-n6qd.md), and [com-qomc](com-qomc.md) concern only the removed feature. Their former repairs are superseded. After [final reconciliation](com-385s.md) verifies deletion and closes, close the three tickets with its evidence before closing this epic.
- [com-9ovy](com-9ovy.md) and [com-gewn](com-gewn.md) also cover surviving existential, witness, closure, or drop paths. [com-3jtd](com-3jtd.md) and [com-4k31](com-4k31.md) still own ordinary view admission and dispatch. Reconcile the exact affected scope in final validation and retain outstanding obligations for surviving paths.
