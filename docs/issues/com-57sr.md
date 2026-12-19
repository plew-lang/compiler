---
id: com-57sr
status: open
deps: []
links: []
created: 2026-12-19T07:51:23Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-604k
tags: [frontend, parser, diagnostics]
---
# Reject unrecognized tokens in trait, implementation and enum bodies

## Divergence

The shared @Plew/Syntax parser drops any token it does not recognize inside a
trait, implementation or enum body: each body loop ends in a fallback
`p.advance()` (syntax package at the pinned revision, `_.pw`
`parseSyntaxTraitDecl` around line 4946, `parseSyntaxImplDecl` around line
5411, `parseSyntaxEnumDecl` around lines 4319 and 4329). design/syntax.md
requires parser failures to keep their location and cause and never to
authorize semantic publication; spec 08 allows only requirements, all without
bodies, in a trait (08-traits.md lines 59 and 139). Found in the com-w8jx
review; reproduced on f8220b3ca with `plewc --check`.

| Program | Today | Expected |
|---|---|---|
| `trait T { type A = NoSuchType }` | accepted; `= NoSuchType` dropped | Source error at `=`: a trait declares an associated type without a binding (spec 08 lines 59, 139) |
| `trait T { type A = I64 }` with `impl S as T { type A = String }` | accepted; `= I64` dropped | the same error at the trait |
| `trait T { 123 foo + bar }` | accepted | Source parse error at `123` |
| `impl S { 123 foo + bar  fn f() -> I64 {...} }` | accepted | Source parse error at `123` |
| `impl S as T { 123 foo + bar }` | accepted | Source parse error at `123` |
| `enum E { A  123 foo }` | accepted | Source parse error at `123` |
| `impl S as T { type A I64 }` (no `=`) | accepted | Source parse error expecting `=` |

## Scope

Every member position of trait, implementation (inherent and conformance) and
enum bodies, plus the variant payload loop: an unrecognized token is a
syntax failure with its original offset, carried as Source through the
compiler's syntax admission. Valid bodies, blank lines and comments parse as
before. The trait-side binding gets its own message, since the spelling is a
plausible mistake rather than noise.

The parser change lands in the shared syntax package; the compiler then pins
the new revision and reseeds in lockstep (Plew.toml). Exercise `--check`,
AOT and ORC entries; malformed programs never execute.

## Relation to other issues

[met-ksi4](met-ksi4.md) owns trait header delimiters (`trait C: A, B {}`,
missing `{`), which pass through the same trait loop fallback. This issue owns
tokens inside the braces. Whichever lands first removes the shared fallback;
the other keeps its own fixtures. A conformance that omits an associated type
binding is [com-7gpq](com-7gpq.md).

## Excluded

Associated type defaults (not in the language; adding them would be a
specification decision). Editor-grade error recovery.

## Completion

RED reject fixtures for every row above (Source classified, original line);
existing syntax controls unchanged; syntax package tests; compiler pin and
reseed; normal suite; independent review.
