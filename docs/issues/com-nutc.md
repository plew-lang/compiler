---
id: com-nutc
status: open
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
