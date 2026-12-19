---
id: com-m5oj
status: open
deps: []
links: []
created: 2026-12-19T10:13:18Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, diagnostics]
---
# Keep Source authority for type uses of a composed value view

## Divergence

A type error in the arguments of a trait value view followed by an extension view loses its Source domain. `value#Marker[any Pair[I32, I32]]#Selection` (with `trait Pair[A, B]: Source[A, Item = I64] + Source[B, Item = String]` and `extension Selection { impl Number as Tag {} }`) reports the correct conflict at the written line, but `compiler_failure_result` gives failure_domain `unclassified`. The reverse order (`#Selection#Marker[...]`) is Source. Reproduced on 02debc4a6, f8220b3ca and the pre-com-w8jx compiler, with and without projections. Found in the third com-w8jx review.

Cause: lowering records the authored type frontier on the original view expression (src/Codegen/Lower/Expr.pw around lines 135 and 451). `lowerValueView` (src/Codegen/Lower/SourceSelection.pw around lines 186-199) then rewrites that node into the extension selector and moves the value view arguments and `expressionTypeUses` to the destination, but not the frontier. `authoredTypeFrontierMatches` (src/SourceTypeUseAdmission.pw) then fails, the failure evidence is None, and the existential check returns the raw diagnostic. diagnostics.md requires the owned request and the written receipt to establish Source.

## Scope

Composed value views in every order and nesting: the frontier moves with the type uses so failures keep Source. Any other type-use failure in the moved arguments (visibility, projection member) is covered the same way. [com-3jtd](com-3jtd.md) owns composed view admission; its composed-view sections do not cover this domain.

## Completion

RED reject fixtures (trait view then extension, with and without a projected argument, Source classified); normal suite; independent review.

