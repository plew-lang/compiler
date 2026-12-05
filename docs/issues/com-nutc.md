---
id: com-nutc
status: closed
deps: [com-ml4t]
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [frontend, generics, mid, ownership, backend]
---
# Remove newtype from type checking and executable preparation

Remove newtype-only semantic identities, inheritance and conversion logic, type/layout cases, adapters, witness handling, ARC/Mid and LLVM paths, and stale product fixtures and consumers. Check auxiliary declaration readers in `tools/relocate_free.py`, `tools/methodize.py`, and `tools/methodize_st.py`. Trace the former producer-to-final-consumer paths. Shared trait evidence, explicit From conversions, ordinary receiver identity, generic instantiation, layout, ownership, and AOT/ORC behaviors remain supported.

## Acceptance Criteria

Remove obsolete metadata and fallback paths rather than leaving dormant cases. Retained coverage includes normal generic nominal Self, ordinary casts, factories, existential conversions and views, ownership/layout, and real AOT and ORC execution. Run focused structural and behavior checks with the coordinated Syntax/compiler revisions.

## Preserved handoffs and verification

- Keep the ordinary receiver, its admitted arguments, and its selected witness from source selection through executable preparation. Preserve the guard against caching while nominal dependencies are open. Check nominal placement with direct, provided, associated, and projected receivers.
- Keep authored cast and From selection, trait view retag, primitive conversions, and existential witness adapters. Remove the former retention fields, Mid place tag, representation edge and their LLVM consumers.
- Preserve ordinary field shape, closure/drop, ARC ownership, recursive enum/struct representation, and FFI scalar lowering. Assert cleanup and actual invocation in the focused native/ORC cases.
- Retire only [mapped cases](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-fixture-inventory.json) and their companions. Preserve source rejection of the removed declarations. Reconcile the former types, AST bridges, Mid and LLVM symbols structurally.
- The exact `0048900d6` build preserved its inputs. Linked AOT passed 24 cases and reproduced the two baseline failures with the same reasons. All six rejection cases and 17 exact-output ORC cases passed. Independent review also ran four ORC controls, one source rejection, and two structural gates. See the [verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/newtype-consumer-removal.json). Full-suite reconciliation and formal self-host are owned by [com-385s](com-385s.md).
