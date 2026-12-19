---
id: com-z05k
status: open
deps: []
links: []
created: 2026-12-18T11:42:26Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [diagnostics, generics]
---
# Report conformance-path ambiguity at the bound with the conflicting paths named

`conformanceAmbiguityDiagnostic` (Mono/Resolve.pw) reports at the trait owner offset, so a where-clause conflict points at the first line of the inherited trait declaration instead of the bound. Reproductions at candidate 6ecd45179 all report `file.pw:1: ambiguous conformance: multiple declaration paths satisfy the source bound`: `where P: L + R` with `trait L: Source[I32, Item = I64]` and `trait R: Source[I32, Item = String]`; `where P: Source[I32, Item = I64] + Source[I32, Item = String]`; `where P: Pair[I32, I32]` through `trait Pair[A, B]: Source[A, Item = I64] + Source[B, Item = String]`. Spec 08 (com-6k7i decision 2026-12-18) makes unprovably equal merged bindings a Source error where the constraint is written; the message should name the merged instance and the conflicting bindings, distinct from member-selection ambiguity. Classify the domain (currently Unclassified). Excluded: the existential path (sibling task) and changing which programs are rejected.

## Acceptance Criteria

Reject fixtures for the three reproductions report the bound line and both bindings, Source classified; existing ambiguity fixtures keep their behavior or are updated with recorded reasons; independent review.

## Review finding (2026-12-19)

At f8220b3ca (and the d1ec32842 generation-1 compiler), the declarations alone
are accepted: `fn f[P](p: P) where P: Pair[I32, I32] {}` and the `L + R` form
produce no diagnostic; a call with a non-conforming argument reports only
"type argument does not conform". Spec 08 makes the merged binding conflict a
Source error where the constraint is written, so the exclusion "changing which
programs are rejected" does not hold: this task's scope needs the rejection at
the written bound, not only the message. Found by the com-w8jx independent
review.

