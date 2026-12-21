---
id: com-n8s6
status: in_progress
deps: []
links: []
created: 2026-12-21T03:34:57Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend]
---
# Specify per-term conformance coherence for trait-to-trait paths and extension overrides


## Problem

Spec 09 lets a type reach one trait through several conformance paths
(direct impls, trait-to-trait edges `impl B as A`, extension impls) and
resolves the overlap at use: the bare use is "not conforming" and `#P`
selects a path. Investigation for [com-uyag](com-uyag.md) showed that this
leaves programs whose meaning depends on where and through which bound a
conformance is looked at, and that no single rule closes them:

- The same concrete `S` (`S: P`, `S: Q`, `impl P as R`, `impl Q as R`) gives
  `viaP[T: P]` the P path and `viaQ[T: Q]` the Q path, with different
  associated outputs, while `needR[T: R](S)` is ambiguous.
- A direct impl beside an edge (`impl K as R`, `impl P as R`, `K: P`) has no
  view that selects the direct path; spec 09's claim that a disambiguating
  `#` always exists is false. Bare `Box[Key].r()` silently picks the direct
  impl while `needR(Box[Key])` is ambiguous.
- An extension override (`extension E { impl K as A }` with `K: B`,
  `impl B as A`) is seen by `k#E.a()` but not by a generic body that derives
  `A` from `T: B`; the compiler answers 2, 1 and "ambiguous" for the one fact
  `K#E: A`.
- A collision of two extensions formed inside a generic body
  (`h[T: B](x: T) = x#E.a()` called with `k#F`) compiles, while writing
  `k#F#E.a()` is rejected; the same hole exists for the per-view-set cycle
  check (spec 09 cycle section).

Probe sources and outputs are recorded in com-uyag ("Research before
deciding").

## Decisions (user, 2026-12-20 / 2026-12-21)

Goal: every type term (including its views) has at most one conformance per
complete trait instance, fixed where the term is written; a generic body
never decides a conformance that the substituted term decides differently.

1. Bare paths. Competing conformance paths of one type to one trait instance
   without extensions (direct vs edge, two edges, conditional overlaps) are a
   declaration error in the module that owns the type. Every edge
   `impl X as Y` lives in X's owner, so all paths reachable from a type are in
   its owner's dependency closure; conditional or generic overlaps use a
   conservative structural check.
2. Within one extension. An extension may override a conformance the type
   already has (including an edge-derived one) at most once; providing two
   competing paths for one type and trait instance inside one extension is a
   declaration error at the extension. Type-subject impls are checked exactly;
   trait-subject edges inside an extension use the same conservative check.
3. Several extensions. When a formed view set contains two extensions that
   both provide the same conformance, the term is rejected where the set is
   formed (use site), like the existing per-view-set cycle check.
4. The term decides. `T := K#E` uses `K#E`'s conformance, including the
   override, in every body: `g[T: A](k#E)` and `f[T: B](k#E)` (A derived
   through `impl B as A`) both call E's witness. A bound-derived path in a
   body proves only that the conformance exists.
5. Consequently a generic body does not reduce a projection through a
   trait-to-trait edge: with `impl P as R { type Item = I64 }`, `T#R.Item`
   under `T: P` stays abstract with R's declared bounds. A body that needs the
   output binds it (`where T: R[Item = I64]`); the call site checks it
   (`viaP(k#E)` with E's `Item = Bool` is rejected there).
6. Generic bodies cannot form view sets. A value whose type is a type
   parameter (not concrete) cannot take `#Ext` or `#!Ext` in a body; a body
   that needs an extension declares it in the signature (`x: T#E`), so view
   sets are only formed where the types are concrete and are checked there.
   `#!E` is allowed only to remove an extension the signature declares.
   Matching `K#E` against `T#E` binds `T := K` (the argument without E); an
   argument whose set lacks E is a type mismatch (no implicit view change).
7. Trait views (`#P`) are unaffected by 6: they add no edges.

## Scope (deliverables)

- Spec text: chapter 09 (path conflicts become declaration errors; remove or
  rewrite the "trait-to-trait conflicts are resolved by `#`" section, the
  "a unique `#` always exists" claim and the shared-body paragraph on
  chain-middle ambiguity; extension override and collision rules; view
  formation in generic bodies; inference through `T#E`; the cycle check's
  formation sites), chapter 08 (the `any P` / `#P` example near the existential
  call rules; associated projections through edges are abstract in bodies;
  "witness grounds fixed at declaration" restated as "the term's unique
  conformance"), chapter 06 (instantiation does not change meaning, restated
  with 4 and 5).
- A decision record in the spec repository's `decisions/` (bilingual) with
  the rationale, the rejected alternatives (strict root model with hidden
  roots in type identity; Swift's current model without per-term coherence;
  call-site rejection of overriding views; forbidding overrides of
  edge-derived conformances) and the Swift comparison (Swift bans overlap
  for the same reason, SE-0143, conformances.tex "Coherence").
- Remaining role of `#P` as a path selector: list each spec and compiler use
  (com-4k31, com-3jtd, com-z05k touch view-path selection) and state whether
  it survives (method-source selection stays).
- Read chapter 09 end to end after the change (large reversal).

## Excluded

Design updates: com-eetl (source-side checks and view formation) and
com-uyag (instantiation contract). Compiler implementation: com-958x (declaration checks 1-2), com-rov3
(override resolution and collisions 3-4 for concrete terms), com-sc6a
(abstract edge projections 5), com-d0na (view formation in bodies 6), and
the instantiation contract in com-uyag (4 for generic bodies). Nominal where
clauses: com-7ebd.

## Completion

Spec and decision record committed in the spec repository; chapters 06, 08,
09 read for stale text and links; each compiler issue above links the
section it implements. Review is the gate of this stage and is done in full
before any design work starts: an independent subagent review of the spec
diff and decision record (fidelity to the decisions above, contradictions
with the rest of the spec, completeness of examples and edge cases, Swift
comparison), each finding dispositioned here, then a review by the user;
the task closes only after the user approves.

## Progress

### Spec revision db07651 (spec repository, branch feature/interpolation-block-expressions)

- 09: "trait-to-trait conflicts are resolved by `#`" replaced by
  "準拠は型の項ごとに一つ（経路の衝突は宣言時エラー）" and
  "拡張による準拠の上書き"; new section "generic 本体は拡張ビューを付け替えない";
  `#P` described as method-source selection only; cycle-check formation sites
  also carry the collision check; cross-references updated.
- 08: trait-to-trait summary, associated projections through edges stay
  abstract in bodies, existential rule restated (erasure keeps only P's
  witness; an edge-derived conformance can be overridden).
- 06: abstract checking may use edge-derived capabilities for existence only;
  instantiation reads the term's unique conformance.
- Decision record: decisions/per-term-conformance-coherence.md.
- Anchor check over the whole spec: no broken in-repository heading links.

Points the text adds beyond the explicit decisions (to confirm in review):
an extension-provided derivation is any derivation using an impl of an
applied extension (an extension that only adds `K: P` overrides `K`'s bare
`R` through a bare `impl P as R`); the body view ban also covers abstract
projections, abstract `Self` and existential values (`Array[T]#E` stays
allowed); abstract subjects in signatures (`T#E#F`) are checked for
collisions conservatively; two edges into one trait instance inside one
extension are always rejected; explicit type arguments for `T#E` are used as
written.

### Independent review of db07651 and dispositions

Reviewer: independent-reviewer subagent (spec 059bdc9..db07651; chapter 09
read end to end; Swift claims checked against SE-0143 and conformances.tex).
Fixes in spec 86d0af9.

1. A generic body could still form an unchecked set by substitution
   (`mk[T](x: T) -> T#E` called from `g[U]` with `k#G`). Accepted, fixed:
   the extension set on an abstract subject in a body must be a subset of the
   set the enclosing signature gives it, including types obtained by
   substituting a callee's signature. Follows from decision 6.
2. Implicit existential opening into `where T: P` conflicts with decision 4:
   the opened T's edge-derived Q witness is not retained. Open: owner decision.
3. Decision 5 breaks generic `for` over `T: Iterator[Item = I64]` and
   `for x in self` in Iterator's provided methods (the core edge
   `impl Iterator as Iterable` binds `Item = Self.Item`). Open: owner decision.
4. Explicit type argument `f[K#E](x: k#E)` made `x#!E` keep E. Accepted,
   fixed: an explicit argument for `T` in `T#E` containing E is an error.
5. An extension that only adds `K: P` implicitly overrides `K`'s bare `R`
   through a bare `impl P as R`. Open: owner decision.
6. Non-reduction must exclude the edge impl's own body and concrete
   receivers. Depends on 3.
7. Abstract-subject collision check: stated that bounds never exclude
   applicability; two edges into one instance in one extension are always
   rejected. Accepted (clarified); shown to the owner.
8. `self#A` reuse is limited to type-subject extension bodies; a
   trait-subject extension body may remove its own extension. Accepted, fixed.
9. The existential rationale is inconsistent (a supertrait can be overridden
   too but is retained). Depends on 2.
10. The ban was broader than needed (`val y: T#E = x`); abstractness is
    judged after normalization. Accepted, fixed by the subset rule of 1.
11. Compatibility impact generalized (type owners' new conformances can
    break downstream extensions and view formation). Accepted, fixed.
12. Swift wording: Swift only assumes at most one conformance and cannot
    enforce it across modules; the adopted model is stated in the body text,
    not as a rejected alternative. Accepted, fixed.
13. Implementation issues do not link the new sections; the list of `#P`
    path-selector uses is missing. Accepted; done after the owner's
    decisions settle the text.
