---
id: com-8b1m
status: closed
deps: []
links: []
created: 2026-12-18T11:42:26Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [diagnostics, generics]
---
# Report conflicting merged associated bindings where the existential type is written

Spec 08 (com-6k7i decision 2026-12-18): when inherited associated bindings of one merged parent instance cannot be proven equal in `any P[...]`, the type is a Source error at the place it is written. The current check runs only when bound existential interfaces are built for a member access (`ExistentialInterfaces.pw` boundExistentialEquations), so `fn take(p: any Pair[I32, I32]) {}` with `trait Pair[A, B]: Source[A, Item = I64] + Source[B, Item = String]` is accepted while the same signature with `p.tag()` is rejected. Move the decision to existential type admission for every written `any` type, including generic targets (`any Pair2[T, T, T, U]`), without repeating inheritance lookup per use; the member-access path then treats a conflict as an internal invariant. Excluded: where-clause conflicts (the general conformance-path check owns them) and the declaration-time alternative, rejected in com-6k7i.

## Acceptance Criteria

Reject fixtures for unused and used parameters, locals, results and generic targets, reported at the written type; run controls for consistent merges and ordinary diamonds; no self-host regression beyond noise; independent review.

## Closure

Folded into [com-6k7i](com-6k7i.md) by user decision 2026-12-18: `Source`
classification needs the written-type receipt, so the move to written-type
admission is part of that task's completion. Its acceptance criteria carry over
there.
