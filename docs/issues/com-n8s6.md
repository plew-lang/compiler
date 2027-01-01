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

## Decisions (user, 2026-12-20 to 2026-12-23)

Goal: every type term (including its views) has at most one conformance per
complete trait instance, fixed where the term is written; a generic body
never decides a conformance that the substituted term decides differently.

Decisions 2, 6, 7 and 8 were redesigned on 2026-12-23 after the fourth
review (see "Redesign after the fourth review" under Progress): extensions
only add, and same-named members coexist by source instead of shadowing.
After the fifth review (same day) 6e-6g, 7 and 8 were revised again: only
adding views are attached to `self` implicitly, and extensions are written
only on concrete terms (see "Owner decisions after the fifth review").

1. Bare paths. Competing conformance paths of one type to one trait instance
   without extensions (direct vs edge, two edges, conditional overlaps) are a
   declaration error in the module that owns the type. Every edge
   `impl X as Y` lives in X's owner, so all paths reachable from a type are in
   its owner's dependency closure; conditional or generic overlaps use a
   conservative structural check.
2. Extensions only add (2026-12-23; replaces the override rules). An
   extension adds methods and conformances; it never replaces one. An
   extension impl (direct `impl K as A` or edge `impl B as A`) that provides
   a conformance the term already has, whether by a bare direct impl, a bare
   edge or another extension in the set, is a collision and an error. This
   covers associated types (no extension changes them) and what used to be
   called an implicit replacement (an extension that adds `B` beside a bare
   `impl B as A` and a direct `A` makes two `A`s). Two candidates for one
   conformance inside one extension are a collision too. Overriding an
   edge's source, the binding rule, the edge-reached replacement ban, the
   generic-subject coexistence ban and the `self#!E` exception all disappear.
   Lost: replacing an owner's conformance (`impl K as Hash` with another
   Hash); wrap the value in a struct instead. Edge-reached behavior is
   changed through a differently named method.
3. Several extensions. When a formed extension set contains two extensions
   that both provide the same conformance, the term is rejected where the
   set is formed (a case of 2).
4. The term decides. `T := K#E` uses `K#E`'s conformance in every body.
   With 2, facts known from part of a term (a bound, an extension body that
   sees only its own extension) hold for the whole term: adding extensions
   only adds facts, and any clash is a collision where the term is written.
5. Generic bodies use edges like supertraits. Methods, projections, `for`
   and callee `where` clauses may use edge-derived conformances, and
   projections through an edge reduce to the edge's binding: under
   `where T: Iterator[Item = I64]`, `for x in it` gives `x: I64` through the
   core `impl Iterator as Iterable`. `any P` likewise uses bare edges out of
   P computed from P's witness (spec 08's `probe` is valid; user,
   2026-12-21); edges inside extensions are not visible through `any P`.
   `trait P: Q` and `impl P as Q` are both usable through `any P`.
6. Same-named members (2026-12-23; replaces extension shadowing). A
   member's source is the type itself (the owner's inherent impl), a trait
   `P` (requirement witnesses and provided methods of `P`, including an
   extension's witnesses and its `impl P { fn … }` additions), or an
   extension's plain methods on a type. For one selector and argument types:
   a. One source holds at most one member: duplicated inherent methods and
      an extension redefining a provided method of `P` are errors.
   b. The type's own members and trait members, or members of different
      traits, coexist, inside or outside extensions. define-once is relaxed
      accordingly: `impl A { fn process() -> String }` and
      `impl A as Job { fn process() -> String { … } }` coexist; a `via`
      alias is a trait member.
   c. An extension's plain method cannot share the signature with any member
      of the term (own, trait or another extension's), so a view never
      changes what a bare name means. Extensions no longer shadow: the
      "`#Ext` view shadows same-named type members" rule and extension
      redefinition of provided methods (spec 4ebd6d7, 2026-08) are removed.
   d. The bare name resolves to the type's own member, otherwise to the trait
      members (ambiguous across traits); `#P` and generic code reach `P`'s.
   e. Inside a conformance impl for `P` (bare, in an extension, or an edge
      `impl B as P`), neither `self` nor the body's `Self` carries `#P`, and
      member lookup on `self` is the ordinary one (d). A requirement of `P`
      hidden by an own member of the same signature is reached with
      `self#P.foo()`. An edge whose source and target share a signature
      makes the bare call ambiguous (`impl Format as ToString`:
      `self#Format.toString()`), never a silent recursion.
   f. Inside an extension's impls `self` and the body's `Self` carry that
      extension (`K#Ext`, `Self#Ext`; `K#AsJob2` without `#Job` in
      `extension AsJob2 { impl K as Job }`). The body sees only its own
      extension; by 4 its knowledge holds for the whole term, and `Self` in
      member signatures is the caller's term at the call site.
   g. The rule behind e and f: a view that only adds names (the enclosing
      extension) is attached to `self` implicitly, because it changes the
      meaning of no written name; a view that reselects among candidates
      (`#P`) applies only where written. Rejected (owner, 2026-12-23):
      lookup on `self` as `self#P` with its type unchanged (an implicit
      change of what a name means); `self: K#P` with body `Self = K#P`
      (every new value returned as `Self` needs `#P`, as in
      `N(a: self.a)#Clone`, and `self` passed as `K` needs `#!P`); no
      implicit view in either kind of impl (a trait-subject extension body
      would need an exception to add its own extension to an abstract
      `self`).
   h. Overload distinguishability (owner, 2026-12-23, fifth review B2). An
      extension's plain method must be distinguishable, by chapter 07's
      overload rules, from every method of the term with the same selector
      (own, trait, or another extension's): `impl Foo { fn f[T](n: T) }`
      with `extension E { impl Foo { fn f(n: I32) } }` is an error, as it
      would be inside one type. It is judged at the extension declaration
      against the subject's visible members, and where a concrete set is
      written for overlaps between extensions (`Foo#E#F`). Chapter 07's
      stale text ("extension methods do not take part in bare
      resolution", "collision detection completes within the module") is
      updated.
   i. Non-method members (owner, 2026-12-23, fifth review C1). An
      extension's plain non-method member (`assoc val`, type alias,
      factory, `via` field alias) cannot share its name with any member of
      the same kind on the term. Together with c and h: an extension never
      changes what an existing name means, and never forms a combination
      the owner could not write in one type (the coexistence of trait
      members aside).
   j. Visibility (owner, 2026-12-23, fifth review C2). Members invisible
      from the module that declares the extension do not count for member
      collisions: privacy is per module and `use` is a DAG, so no site sees
      both. An extension in the type's own module sees and counts private
      members. Conformance collisions always count, whatever is visible,
      because generic code uses conformances without naming them
      (`Set[Foo#E]`).
   Why: once nothing is shadowed, a retroactive conformance whose
   requirement name collides with an existing method (the reason the
   same-name ban was lifted on 2026-05-26) works by coexistence: trait
   members always have a selector (`#Job`), plain methods have none.
7. Extensions only on concrete terms (2026-12-23, after the fifth review;
   replaces the signature-only allowance of the fourth redesign, which had
   replaced the full ban). An extension set (`#E`, `#!E`) is written only on
   a concrete term. None goes on a type parameter, an abstract associated
   projection, a type that contains either (`Array[T#E]`, `Box[T]#E`), the
   abstract `Self` of trait, edge and extension bodies, `Self` in member
   signatures (it stands for the caller's term), or an existential (`p#E`,
   `(any P)#E`). The only abstract term with an extension is `self`/`Self`
   inside that extension's own impls (6f): it shows the extension the
   caller already applied and forms no new set; it cannot add another
   extension or remove its own. Generic code gets extension behavior
   through bounds, with the caller writing the view (`g(x: it#ChunkOps)`
   for `where T: Chunked`); a generic type that needs other behavior for
   its elements wraps them (`struct ById[T] { val v: T }`). Trait views
   (`T#P`) are unaffected.
   Why: whether `K#E` is valid depends on what `K` does not have. Collision
   is anti-monotone: `Foo#A` and `Foo#E2` can each be valid while
   `Foo#A#E2` collides. Bounds, `Self` and existentials say only what a
   type has at least; that knowledge survives substitution and is why a
   generic body is checked once. An extension on an abstract term cannot be
   judged there and must be judged where the type becomes concrete. Those
   sites multiply with every abstraction feature (call sites through
   `Self#X`, aliases, projections, generic-to-generic instantiation), do not
   exist for existentials (opening `any Q` into `T#E` forms `H#E` on the
   hidden type), and need further rules for inference and removal because
   `K#E#E = K#E` has no unique split (fifth review A1-A4, C4 and the two
   extra rules). Errors found only at instantiation also give up modular
   checking of generic code. One conformance per term, retroactive
   conformance by extensions, and checking abstract code once without its
   concrete type cannot all hold; precedence (overrides) makes validity
   monotone again but brings back the meaning changes that removed
   overrides (2).
   Lost: `T#E` in signatures and type declarations (`Set[T#ById]`), and
   `Self#X` in member signatures (write the concrete term, `-> Foo#E2`).
   Previously decided and withdrawn: `T#E` in signatures with call-site
   judgment (fourth redesign; the first ban's reason, overrides falsifying
   bounds, was gone, but the collision check's need for negative knowledge
   was overlooked). Rejected earlier: `(any P)#E` (owner: the rules get
   complicated).
8. One judgment, run as early as its inputs exist. Collisions (1-3, 6c),
   and the per-view-set cycle check are one judgment on a term's
   conformance table. It runs at (1) the type's owner module for the bare
   term (conservative structural check for generic or conditional bare
   overlaps), (2) the extension declaration, and (3) every site that writes
   an extension set on a concrete term (value views, annotations,
   signatures, generic arguments, a concrete `self` in an extension body).
   Substitution forms no new set, since abstract terms take no extension
   (7). At (2) an impl with a concrete subject is judged exactly against
   what is visible; one whose subject is abstract or contains a type
   parameter is rejected only for what fails for every subject it can apply
   to (derivable from the bound and its supertraits, visible bare
   declarations, and bundle impls that apply under the same bound: a cycle
   inside the bundle, an edge into a trait every subject already reaches).
   Collisions that only some subjects hit are judged exactly at (3).
   Placement decides only when an error is found.

## Scope (deliverables)

- Spec text: chapter 09 (path conflicts are declaration errors; extensions
  only add, collisions instead of overrides; same-named members coexist by
  source and extensions do not shadow; `self` in extension and trait impls;
  `#!Trait`; extension sets only on concrete terms (type parameters,
  `Self`, projections and existentials take none); where the one judgment
  runs; the cycle check's formation sites), chapter 08 (define-once
  relaxed for trait-derived witnesses; `self` in a trait impl carries no
  trait view; inherent members take the bare name; `any P` and bare edges;
  projections through edges reduce), chapter 07 (method coexistence,
  overload text that mentions extension shadowing, distinguishability of
  extension methods and where it is judged), chapter 06 (generic
  bodies use edges; no extensions on type parameters; instantiation
  does not change meaning). Other chapters that mention `#Ext` shadowing or `#!`.
- A decision record in the spec repository's `decisions/` (bilingual) with
  the rationale (including the history of how overrides entered and why
  they are removed), the rejected alternatives and the Swift comparison
  (Swift bans overlap for the same reason, SE-0143, conformances.tex
  "Coherence").
- Remaining role of `#P` as a path selector: list each spec and compiler use
  (com-4k31, com-3jtd, com-z05k touch view-path selection) and state whether
  it survives (method-source selection stays).
- Read chapter 09 end to end after the change (large reversal).

## Excluded

Design updates: com-eetl (source-side checks and view formation) and
com-uyag (instantiation contract). Compiler implementation issues
(com-958x, com-rov3, com-sc6a, com-d0na) are rescoped to the final
decisions after this review; the instantiation contract stays in com-uyag.
Nominal where clauses: com-7ebd.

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
`R` through a bare `impl P as R`; superseded: now an error, decision 2); the body view ban also covers abstract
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
   the opened T's edge-derived Q witness is not retained. Resolved by revised
   decisions 2 and 5: edge-reached conformances cannot be replaced, so Q
   computed from P's witness is the term's Q.
3. Decision 5 breaks generic `for` over `T: Iterator[Item = I64]` and
   `for x in self` in Iterator's provided methods (the core edge
   `impl Iterator as Iterable` binds `Item = Self.Item`). Resolved by revised
   decision 5: projections through edges reduce.
4. Explicit type argument `f[K#E](x: k#E)` made `x#!E` keep E. Accepted,
   fixed: an explicit argument for `T` in `T#E` containing E is an error.
5. An extension that only adds `K: P` implicitly overrides `K`'s bare `R`
   through a bare `impl P as R`. Decided: an error (revised decision 2).
6. Non-reduction must exclude the edge impl's own body and concrete
   receivers. Moot: there is no non-reduction rule any more.
7. Abstract-subject collision check: stated that bounds never exclude
   applicability; two edges into one instance in one extension are always
   rejected. Accepted (clarified); shown to the owner.
8. `self#A` reuse is limited to type-subject extension bodies; a
   trait-subject extension body may remove its own extension. Accepted, fixed.
9. The existential rationale is inconsistent (a supertrait can be overridden
   too but is retained). The rationale is replaced: `any P` keeps the term's
   P witness and supertrait witnesses captured at erasure, and derives bare
   edges out of P from them. The supertrait-override bound check is decided
   in decision 2 (an error).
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

### Owner discussion after the review (2026-12-21)

Decisions 2, 4 and 5 above were revised in this discussion. The spec text
(86d0af9) and the decision record still state the earlier versions and are
not yet rewritten.

Alternatives considered and rejected (go into the decision record):

- Keep "no reduction through edges" (old decision 5). Generic `for` over
  `T: Iterator[Item = I64]` stops typing as I64, and existential opening
  cannot supply the term's edge-derived witness.
- Allow in generic bodies only conformances of traits written in `where`
  (and supertraits); nothing through edges. Generalizes the user's proposal
  to allow `for` only under `where T: Iterable` or on concrete types. Sound,
  but `where T: Iterator` can no longer iterate with `for`.
- Bound-local edge semantics: inside a body an edge-derived conformance is
  the edge applied to the bound's witness whatever extensions the argument
  carries. Sound only if such conformances never satisfy a callee's `where`
  or a type's constraint (`first[U: Iterable]` would return String where
  the body expects I64; `Set[K#E]` would mix two Hash conformances), and the
  same value behaves differently inside and outside the body.
- Allow overriding edges and edge-reached conformances now, with the
  conditions in decision 2's later-relaxation note. Little demand; can be
  added later.

Open points (to confirm while rewriting the spec):

- Implementation issues follow the revision: com-sc6a was "abstract edge
  projections" (non-reduction) and must be rescoped to reduction through
  edges; com-rov3 to the revised override rules; com-958x unchanged.

### Second independent review (spec 86d0af9..2fa0e07) and dispositions

Reviewer: independent-reviewer subagent (chapter 09 read end to end; 08
existential and projection parts, 06 generic body checking, the decision
record). Fixes in spec 70a5239.

1. Sets formed by substituting type arguments into a callee's signature at a
   concrete call site (`T#E` with `T := K#F` gives `K#F#E`) were not listed
   as check sites, and "every concrete term is written somewhere" was false.
   Accepted, fixed: substitution sites are formation sites (decision 8 (3)).
2. The subset rule (types in a body may carry only extensions the signature
   gives the subject) admits `x#E` on `x: T` when the signature mentions
   `T#E` elsewhere (a return type), while decision 6 as stated by the user
   forbids `#Ext` on type-parameter values. Resolved by the revised
   decision 6 (no extension sets on terms with type parameters).
3. Extension-edge collision checks were stated against all bare declarations
   of the program, contradicting decision 8's "visible there" and the
   existential example. Accepted, fixed.
4. Overriding an edge's source can break a binding another conformance puts
   on the edge's target (`trait C: A[Item = I64]`). Accepted, fixed by
   generalizing decision 2's binding rule (recorded above). The text's extra
   rule "an override must not remove a conformance" was beyond the
   decisions and is removed; with the binding rule no conformance is lost.
5. The conservative judgment rejects an extension that overrides a type's
   direct conformance beside a trait-subject part reaching the same trait
   by a bare edge (`extension X { impl Iterator { … } impl MyList as
   Iterable { … } }`), although the only case where both apply
   (`MyList#F#X`) is judged exactly at its formation site. Resolved by the
   revised decision 8 (2): an abstract-subject impl is rejected at the
   declaration only for what fails for every subject.
6. The example used a conditional trait-to-trait edge, which the spec does
   not define. Accepted, removed (see 4).
7. Whether a body may equate projections of `T#E` with those of `T`
   (`where T: P[Item = I64]`, `x: T#E`, E overriding K's P with
   `Item = String`) is unspecified; equating them is unsound. Resolved by
   the revised decision 6: `T#E` is not written.
8. Minor: the record's "a direct impl is reachable only through
   `where T: A`" also holds through subtrait bounds; terminology (導出 vs
   候補); 06's `type Item = I64` lacked its edge; 08's opening sentence did
   not mention edge witnesses. Accepted, fixed. The record numbers decisions
   1-7 (task 6 and 7 merged, task 8 is record 7).

### Third independent review (spec 70a5239..bcaa9ce) and dispositions

Reviewer: independent-reviewer subagent (chapter 09 end to end; 06, 08 and
other chapters by search; the record in both languages). Decisions 1-5 and
7, other chapters, anchors and the language pairing were found consistent.

1. The `self#!E` exception is unsound for abstract and generic subjects
   (E's own override or own provided conformance changes under removal).
   Owner decision: remove the exception (decision 6). While checking it, a
   second hole was found: a generic-subject impl body in E misreads a
   conformance E overrides for a matching concrete subject. Owner decision:
   the coexistence ban (decision 6).
2. `Self` inside an extension's impls was undefined (`assoc fn` operands,
   `type Iter = Self`). Fixed: defined as in decision 6.
3. The ban's wording did not cover the abstract `Self` of trait and edge
   bodies, although the definition of abstract subjects did. Fixed.
4. "Every term with an extension set is concrete" ignored the implicit
   `Self#E`. Fixed: stated as the one implicit case, part of a concrete term.
5. "`self` cannot take another extension" contradicted concrete-subject
   bodies. Fixed with the exception's removal (stated for abstract and
   generic subjects only).
6. The cycle section's "declaration consistency is rejected eagerly"
   conflicted with partial collisions being judged at use. Fixed: only what
   fails for every subject.
7. "Fails for every subject" had no procedure. Fixed: derivable from the
   bound and its supertraits, visible bare declarations, and bundle impls
   that apply under the same bound.
8. Examples: missing `impl K as P`; `g(x: k#E)` named an error example.
   Fixed.
9. Monotonicity of removal did not cover the binding rule. Moot after 1
   (removal remains only on concrete terms, judged exactly).

### Fourth independent review (spec bcaa9ce..c14017e) and redesign (2026-12-23)

The review found the record's Impact still naming the removed `self#!E`
exception (F1), the coexistence ban misfiled as a "fails for every subject"
error (F2), no procedure for "may override a matching subject" (F3), the
implicit `Self#E` missing from the record (F4), and F5: a type-subject
extension impl typed with `Self = K#E` serves as the witness of `K#F#E`
while F overrides K's `Hash`, so `-> Set[Self]` returns a set laid out with
the other hash. F6-F9 were minor.

Owner discussion (2026-12-23) traced every defect found so far to one
shape: code that sees part of a term (generic bodies, extension and trait
bodies, existentials) reasons from facts that an override in the unseen
part changes; trait-to-trait edges propagate the change. History: extensions
were additive (2025-09 SPEC.md: same-name methods rejected); 2026-05-26
lifted the ban so a retroactive conformance can use a requirement name
that collides with an existing method, by `#Ext` shadowing; 2026-08-08 let
extensions shadow provided methods; 2026-12-21 (db07651) formalized the
shadowing as conformance override. The redesign (decisions 2, 6, 7, 8)
removes overrides and shadowing; F1-F9 are moot with it. Considered and
rejected: behavior-only overrides with term dispatch (sound for types but
keeps the dispatch obligation everywhere); keeping method shadowing (a view
call and a generic call answer differently); shadowing only for trait
impls as a special case (replaced by coexistence by source); keeping
define-once (asymmetric inside and outside extensions); `(any P)#E`.

### Fifth independent review (spec c14017e..4fa3c0e) and dispositions

Fixed in the spec (editorial, within the decisions): string interpolation
in the AsJob2 example (`{…}`); 08's AWithQ example (`a#AWithQ.foo()` is
ambiguous under 6, now `a#AWithQ#Q.foo()`); `#P` is also needed when the
type's own member takes the bare name (09 method-source sections); "never
changes a bare name" weakened to "never silently" (a bare call can become
ambiguous); "same signature" defined as selector plus argument types;
"both have the same conformances" corrected to "the conformances the body
uses are the same"; edge `self` is `Self#Ext`; the `Index[T]` example
rewritten with a bound and a trait-subject `ById` (the old one violated
09's own "T#E needs an impl that applies under the bound" rule).

Open, for the owner (design, not settled by the decisions):
- A1: `Self#X` in member signatures. Substituting `Self` with the caller's
  term (`-> Self#E2` called on `foo#A#Bar`) forms `Foo#A#Bar#E2`, which no
  listed site judges. Proposed: the call site is a formation site (as for
  type parameters); decide where `Self#X` may be written in signatures.
- A2: implicit opening of `any P` into a callee whose signature has `T#E`
  forms `H#E` on the hidden type. Proposed: no opening for a type parameter
  that carries an extension set in the callee's signature.
- A3: inference of `T#E`. `tag[T](x: T) -> T#E` with `k#E` infers
  `T = K#E` while `tag[K#E]` is an error; several positions (`T#E`,
  `T#G`) can disagree. Proposed: `T`'s binding never contains an extension
  the signature attaches to `T`, from any position, inferred or explicit.
- A4: `T#!E` on type parameters. Proposed: only cancelling an extension
  the signature itself attached (`T#E#!E = T`); otherwise an error.
- B2: chapter 07 (overload distinguishability, "extension methods do not
  take part in bare resolution") against 6c: does an extension's plain
  method need to be distinguishable from every member by 07's rules
  (`fn f[T](n: T)` vs extension `fn f(n: I32)`)? Proposed: yes, judged
  where the set is formed; update 07.
- C1: non-method members an extension adds (`assoc val`, type aliases,
  factories, `via` field aliases). Proposed: an extension's plain member
  cannot share a name with any member of the same kind.
- C2: visibility. Do private members or unexported helpers count in 6a/6c?
- C3: lookup on `self` in conformance impls: an edge whose source and
  target share a signature (`impl Format as ToString { fn toString() {
  return self.toString() } }`) now recurses (write `self#Format`);
  `self.foo()` vs `val s = self; s.foo()` differ; whether `Self.make()`
  follows the rule; `self#Q` for another trait. Weigh against making the
  type of `self` carry `#P`.
- C4: what counts as a signature: local functions and closures in a body,
  associated type bindings, generic type aliases, `where T#E: Q`.
  Proposed: the declaration's own interface (parameters, result, where
  clauses, fields, impl headers, associated type bindings); local functions
  and closures count as body.
- Two rules in the spec go beyond the recorded decisions and need the
  owner's confirmation: a `T#E` with no impl of `E` that applies under the
  bound is an error; the `self` of an extension impl whose subject contains
  a type parameter takes no further extension and loses none.

### Owner decisions after the fifth review (2026-12-23)

- `self` in impls: decisions 6e-6g. Only the enclosing extension is
  attached implicitly; a conformance impl's `self` carries no `#P`. This
  removes C3 (no recursion through a hidden `#P`, `self.foo()` and
  `val s = self; s.foo()` agree).
- Root cause of A1/A2: extension validity needs negative knowledge (what a
  type does not have) and abstraction carries only positive knowledge.
  Decision 7 now writes extensions only on concrete terms; decision 8 has
  no substitution sites.
- Settled by decision 7 (nothing left to decide): A1, A2, A3, A4, C4, and
  both extra rules (`T#E` cannot be written; the `self` of an extension
  impl with an abstract or generic subject neither gains nor loses an
  extension).
- B2, C1 and C2 decided as proposed: decisions 6h, 6i and 6j. No design
  point from the fifth review remains open.
- Spec, decision record and chapters 06/07/08/09 rewritten for 6e-6j, 7
  and 8 in spec 3227998; the record now narrates the owner's deliberation
  (sourced from the session transcripts).

### Sixth independent review (spec 999ba83..3227998) and dispositions

Fixed in spec 3181cba (editorial): the `use` keyword as an example
function name; 09's stale "two views providing one name are ambiguous"
(plain extension methods now collide where the set is written); the
record's claim that a view never makes a bare call ambiguous, limited to
plain extension methods (an added conformance can still make two traits'
members ambiguous); non-owner phrases inside the history's owner
quotations, the English and Japanese quotations aligned, and the `probe`
timing.

Open, for the owner:
- Q1 decided (2026-12-24): keep `#!P`. The review's premise was wrong:
  `A#P` is part of the type and flows through generics with no implicit
  cast to `A`, so `#!P` is needed regardless of the withdrawn
  `self#!Job` (main's chapter 12 already said `A`/`A#P` change with
  `#`/`#!`). 09 now defines it next to the view normal form: it removes
  the selector and keeps the extension set (`A#E#P#!P` is `A#E`), names
  the full trait instance, re-selects with `a#P#!P#Q`, and is written on
  abstract terms like `#P`. Reviewed independently; the record lists
  removing `#!P` as a rejected alternative.
- Q2 `Self` in member signatures at a call site ("the caller's term") has
  no normative rule: whether it keeps extensions only or trait selectors
  too (`n#Clone.clone()`), whether input positions (`other: Self`) take
  the same term, and spec 18-examples' "views do not propagate to return
  values". Proposed: the receiver's term without its trait selector, in
  input and output positions; state it in 07.
- Q3 An extension's `impl P { fn … }` is a member of source `P` in
  decision 6 and the spec, while the assistant told the owner on
  2026-12-23 01:29 that its source is the extension; the change was made
  in the spec rewrite without discussion. Proposed: keep it as `P`'s
  member (selected with `#P`, as in 09's `s#E#A.same()`).
- Q4 The strict-root model was replaced by "instantiation reads the
  substituted term's conformance" without an explicit owner ruling.
- Q5 6h for a generic-subject extension (`impl[T] Box[T] { fn f(x: T) }`
  beside `Box`'s `fn f(x: I64)`): judged at the declaration with chapter
  07's conservative rule, or where `Box[I64]#E` is written. Proposed: the
  declaration (the owner could not write that pair either).
- Q6 6i's "same kind" is undefined (fields and `via` aliases, extension
  type aliases and associated types, values and methods). Proposed: an
  extension's member cannot share a name with any member the owner could
  not define under that name in one type.
- Q7 6j at set-forming sites (`Foo#E#F` with `E`'s non-public method and
  `F`'s public one). Proposed: count the members visible from the site
  where the set is written.
- Q8 `self#!E` in a generic-subject extension impl (`Box[T]#E` to
  `Box[T]`): 09's reason (the bound may come from `E`) holds only for
  trait subjects, and the ban stops passing `self` to `fn g[U](b:
  Box[U])`. Proposed: allow removing the extension's own view for
  type-parameter subjects; keep it banned for trait subjects.
- Q9 `#!X` naming a view the term does not carry (`k#!E` without `E`,
  `a#P#!Q`, `a#P[I64]#!P[Bool]`): the spec states the result for neither extensions nor trait
  selectors. Proposed: an error for both, as `#P` on a non-conforming
  type and `#E` without an applicable impl are errors.
- Q10 A type argument may carry a trait selector (`T = K#Q` from
  `f(x: k#Q)`), while a generic body's `x#P` and `x#!P` are checked once
  on the abstract `T`. Substitution then forms `K#Q#P`, which the view
  normal form rejects, and `T#P#!P` is `T` only if selectors are layered
  rather than collapsed. Validity of `T#P` depends on `T` carrying no
  other selector, the same negative knowledge that ruled out extensions
  on abstract terms. Pre-existing on main; to be settled with Q2 and Q9.

### Design challenges of trait-subject extensions (2026-12-26)

The owner found the extension rules too implicit while going through Q8 and
asked for the root problems behind the open points before settling them
one by one. They are written up in
[traitにおける拡張機能設計の課題](https://github.com/plew-lang/spec/blob/main/design/trait-extension-challenges.md)
(spec repository, same branch as the other revisions). The document sets no
rule and proposes no solution; it gives the criteria for comparing designs.

- Q2-Q10 stay open. A redesign may replace some of them, so none is applied
  to the spec until the owner chooses a direction.
- Rewritten on 2026-12-29 around one root problem, as agreed with the owner:
  whether an extension can be added or removed depends on everything the
  term has, while a trait shows only that it has at least `P`. An extension
  riding on a returned `Self` (Q2) is a problem of extensions as a whole,
  with a concrete subject too, and is no longer listed as a root problem.
- The rewrite was reviewed independently against the rules of spec f17e4e2,
  then re-reviewed after the corrections; no contract violation remained.
  The last wording fixes (one concern, four suggestions, all accepted) were
  checked by the author only. The reviewer noted that type parameters
  without a trait bound and `Self` in a member signature hide the term too;
  the document says so next to the root problem. Examples were checked
  against the rules, not with the compiler, and no exhaustive collision
  matrix exists yet.
- Found in 09 during the review, not yet fixed: the wrapper example
  `impl[T] ById[T] as Hash where T: Identified` gives no `Eq`, which the
  standard `Hash: Eq` requires; and "two views adding the same signature
  from traits make a bare call ambiguous" does not exclude two extensions
  adding it to the same trait, which is an error where the set is written.

### Genus study (2026-12-29)

Sources read: Genus (PLDI 2015), the Genus and Familia chapters of Yizhou
Zhang's dissertation, and the authors' compiler
(github.com/yizhouzhang/genus at dfc7def9, last commit 2018-01), built
locally with Polyglot 256b116e and JDK 8 and run on 58 small programs plus
one two-file case. The technical report with the formal rules could not be
downloaded and was not read.

How it works: a constraint `Q[T]` (a trait) is satisfied by a named model,
and one constraint instance may have many models. The chosen model is
recorded where the constraint is required (`Set[K with E]`), not on the
element, which stays `K`. Omitting `with` uses the only enabled candidate;
more than one is an error.

Why the root problem does not arise: satisfying a constraint again is always
legal, so no code needs to know what a type does not have; the model is fixed
where the generic code is written; types keep different models apart; an
existential packs its model. In the terms of the challenges document Genus
gives up uniqueness and keeps the other three properties.

Observed with the compiler ("type checks" means it was not run):
- `where P[T] p` calls `g[T with E[T with p]](x)` once checked; passing a
  type that has its own `q` still uses `E`, and its own `q` is unchanged.
- Turning "some T with P" into "some U with Q" through `E` type checks.
- A result returned through a model is the plain type. `Box[B]` and
  `Box[B with E]` do not mix, and neither do two models with equal bodies.
- `use E` for a model of `Q[T]` that needs `P[T]` is rejected by the
  termination condition; instantiated (`use E[A with AP]`) it is accepted.
  The compiler never makes trait-to-trait satisfaction a default; the rule
  itself is in the unread report.
- With two constraints that share a prerequisite (`where QR[T] a, QS[T] b`),
  leaving the prerequisite's model to the default in the body is an
  ambiguity error when forming `Box[T]` or passing `x` on to a function that
  requires it (a direct method call crashes the compiler instead); the
  caller may pass models that disagree on it (measured: 1 and 2).
- The same spelling `Box[A]` means different types in files with different
  `use`; the mismatch is a type error at the boundary.
- Nested satisfaction is written out in full
  (`W[W[A]] with WQ[W[A] with WQ[A with QA]]`, run). One level found through
  `use` runs. Two levels through `use` are unconfirmed: no code is generated,
  and the case still "compiles" with the leaf model removed.

Limits: no associated types (Familia has them); soundness of Genus is
unproven, Familia's core calculus is proved sound. The compiler is
incomplete: ambiguous bare method calls crash it, code for some existential
and `use` cases is not generated, and unlike the paper it does not use a
single non-enabled model as the default.

### Design options compared (2026-12-29)

[traitにおける拡張機能設計の比較](https://github.com/plew-lang/spec/blob/main/design/trait-extension-options.md)
compares designs on the same scenes and on the six criteria: A keep the
current rules, B state in a bound that an extension can be applied, C treat
an extension's methods as qualified calls that leave the type alone, D choose
conformances at the constraint (Genus), E wrapper types only, F narrow a term
to its visible conformances before extending it (G was added later, below).
It sets no rule; nothing is
decided until the owner chooses.

The first draft recommended D. An independent review overturned that, and the
main grounds were reproduced: an extension that also conforms `Array[Money]`
needs no rebuilt array (`plew run` prints `[m1;m2;]`), so D's claimed
advantage was wrong; `Set` in std carries no constraint on its type
declaration, so D would not record the choice; an extension is a bundle of
impls, so `with E` need not name one conformance. The review also applied
wrapper types to E only, and proposed F. All its corrections were accepted.

A second draft recommended C with F examined first. The re-review overturned
the F part: F brings back the removed conformance override in an explicit
form. The type's own `P` witness keeps using its hidden conformance while the
narrowed term answers with the added one, so `-> Set[Self]` and
`-> Array[Self]` can be misread, also through `where U: P`, where changing
how `Self` is read cannot help. This is the hole that removed overrides, and
the decision record's reconsideration condition applies. Its findings were
accepted.

The document recommends C, with wrapper types for adding conformances to
abstract subjects, and keeps D and F out for now. If C is chosen, the points
to settle first are whether an extension body's `self` has the conformances
its own extension adds, how one of several candidates inside one extension is
selected, how methods of one extension call each other, and what remains of
Q2-Q10.

Compiler gaps seen during the review: met-30q7 (implicit opening, already
filed) and [com-e9ys](com-e9ys.md) (a trait-subject extension body does not see its own
extension's conformance).

#### Option G (2026-12-30)

The owner proposed option G: separate methods from conformances as in C, give
every conformance its own name as in Genus, and let only the module that
defines a type write an unnamed conformance, about that type. Named
conformances are chosen where a constraint is satisfied, so this is D without
bundles and without unnamed trait-to-trait conformances.

- Measured in Genus (`cases6.txt`, t81): a named `P` to `Q` model used from an
  abstract body beside the type's own `Q` gives `2 6`; the two coexist.
- std and the compiler sources contain no unnamed trait-to-trait conformance
  and no trait requirement conditioned on `Self` or an associated type. Spec
  11 relies on an unnamed `impl Iterator as Iterable`, which G removes.
- The review supports G as the leading option and found holes that survive a
  constraint on the `Set` declaration: a conditional requirement
  (`where Self: Hash`) implemented by a type that cannot receive the caller's
  choice (reproduced: the implementing side rejects the predicate, and
  without it uses the type's own conformance), and an associated-type binding
  that names the type but not the conformance chosen for its bound. The
  document records candidate rules for both, and one rule for evidence
  received along several paths. All findings were accepted.
- Unnamed conformances written by the trait's owner cannot collide with the
  type owner's, because the `use` graph is acyclic. Whether to allow them is
  an owner decision; the owner's proposal allows type owners only.

The document now recommends G as the leading option, subject to an exhaustive
check of the received-evidence rule and the candidates, with C as the
fallback. G and C agree on methods only: C keeps extension terms (`K#E`), so
moving from C to G later is a redesign. Nothing is decided.

#### Who may write unnamed conformances (2026-12-31)

The owner wants an unnamed `impl Q as P` and assumes that a trait's owner may
write unnamed conformances for foreign types. The owner asked whether both
Q's owner and P's owner can be allowed to write `impl Q as P`. The result is in
[trait-conformance-ownership.md](https://github.com/plew-lang/spec/blob/main/design/trait-conformance-ownership.md).

- Coherence holds for both directions under two rules: (A) a trait that
  received foreign subjects is not conformed to a foreign trait by its owner,
  and (B) P's owner accepts either any number of foreign types or a single
  declaration for a foreign trait, per possibly overlapping instance of P. The
  exclusion between the two is not needed for coherence: it keeps an ordinary
  conformance added upstream from breaking another module, as in Rust. A module that wrote one of the conflicting declarations then
  always sees the whole conflict. Checked by proof, by exhaustive search over
  small programs, and by two independent reviews; each rule is necessary. That
  exclusion was added after the second review round and is covered by the
  proof and the search only.
- Allowing only P's owner (as Rust does) needs rule B alone, and widening it
  to both directions later keeps existing programs valid. The document
  recommends starting there.
- Independent of the direction, letting a trait's owner conform foreign types
  breaks "methods depend on the receiver type, not on `use`" (spec 05 and 15).
  Two silent switches were reproduced: a function-typed field against a trait
  method ([com-bbsq](com-bbsq.md)), and an upstream inherent method added
  later. A candidate rule is recorded, not decided.
- An unnamed trait-to-trait conformance also applies to a named P, and it
  brings back the path, chain and cycle checks that option G had removed.

Nothing is decided; spec rules are unchanged.

#### Scoped `apply` (2027-01-01)

The owner dropped unnamed conformances written by a trait's owner: what a
value can do must be readable from the type's module and the extensions in
effect, and `use` alone must not add behavior. The comparison above is kept as
evidence only.

The owner proposed `apply E`: an extension takes effect in a lexical scope
(a function or a component) and does not change the type of a value, so
assignment is unaffected. The owner expects it to work for type subjects and
asked for a close check of trait-subject conformances (`impl P as Q`).
Findings, from two independent reviews, small models rerun here and two Genus
programs; `apply` is not implemented and no rule is decided:

- **Hidden conformances are ignored silently.** With `apply E` on a concrete
  type that has its own Q, two candidates are visible and the use is an error.
  On `T: P` or `any P` only E's Q is visible, so the type's own Q is bypassed
  without a diagnostic (reproduced in Genus with an explicit `with`: a type's
  JSON that masks a password is replaced by the generic one). This needs an
  abstract subject or receiver; `impl K as Q` does not cause it.
- **An unconditional `apply E` reaches every type with P.** Types with their
  own Q become unusable in the scope, and `Array[K]` gets Q in two ways (as a
  whole through P, and through its elements).
- Evidence can grow without bound in mutually recursive generic functions that
  apply `P` to `Q` and `Q` to `P` (reproduced in Genus; fatal to
  monomorphization).
- Candidate: an extension without conformances applies anywhere; a
  trait-subject conformance takes effect only for concrete types named in the
  declaration (`apply E for K`), where it means what `impl K as Q` in an
  extension means, and everything E adds to K is checked at that line. Naming
  `T` would document the bypass in the body but not to the caller.
- Needed for type subjects as well: (1) at each call, the evidence passed for
  one type, including evidence recorded in argument types, supertraits and
  trait-to-trait edges, must give each trait instance one conformance (two
  extensions that are valid alone can disagree); (2) a constrained type
  records the whole derivation, including premises and supertraits, not the
  extension name; (3) `Set` and `Dictionary` must carry their constraints on
  the type declaration, which they do not today; (4) an associated-type
  binding must say which conformance meets its bound. A sorted `Array` is no
  longer protected, unlike today's `Array[K#ByName]`.

Exhaustive search over one type and three traits (19,089 configurations): with
each extension checked alone, 0 uses bypass an unnamed conformance but bodies
can hold two conformances; checking all evidence passed together gives 0 of
both. Associated types, parameterized traits and existentials are covered by
reasoning only, and the `apply E for K` form by a small counting model only.
