---
id: com-3pyg
status: open
deps: []
links: []
created: 2026-12-19T07:51:23Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, diagnostics]
---
# Resolve type names in unused function signatures

## Divergence

`fn h(y: Zqxwv) {}` with no declaration `Zqxwv` is accepted by `plewc --check` and normal compilation when `h` is unused (the d1ec32842 and f8220b3ca compilers alike). Once `h` is called, the program fails with an unrelated message ("cannot establish this value's type from the available context"). Declaration-owned type uses are checked by declaration preparation for every declaration, used or not (frontend-handoffs.md section 1; reject fixtures such as `unused_any_nested_self_input` rely on it). Found in the com-w8jx independent review.

## Scope

Unknown type names in function, method and requirement signatures are Source errors at the written name, whether or not the declaration is reachable, with the same diagnostic as a used declaration.

## Excluded

Bodies of unused functions beyond what lexical body checking already covers.

## Completion

RED fixtures (unused and used function, method parameter, result type); implementation at the owning name-resolution or type-use admission; normal suite; independent review.

