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
2. Overrides (revised 2026-12-21 after review). A conformance reached
   through a trait-to-trait edge cannot be replaced by anything: an
   extension's direct impl, an extension edge, or a bare edge reaching it
   another way is an error. An extension may override a bare direct impl
   `impl X as A` at most once, and only with an impl it writes itself that
   targets A: a direct `impl X as A` or an edge `impl B as A`
   (`extension ToStr { impl Format as ToString }` makes `v#ToStr` override
   V's direct ToString; `v.toString()` stays V's own). An implicit
   replacement is an error: `extension H { impl L as P }` with a bare
   `impl P as R` and L's direct R would replace R without H mentioning it.
   Overriding the source of an edge is allowed; the edge then applies to the
   overriding conformance (`impl K as B` in E changes `K#E`'s A derived by
   `impl B as A`). Two extension-provided derivations of one conformance
   inside one extension are an error, at the extension declaration when
   they fail for every subject (decision 8 (2)), otherwise where a term
   applying the extension is written. An override must also satisfy what
   the term's other conformances require of the overridden trait: with
   `trait Sub: Super[Item = Foo]` and `K: Sub`, an extension's
   `impl K as Super { type Item = Bar }` is an error (user, 2026-12-21),
   because a body under `where T: Sub` derives `T.Item = Foo`. The same
   holds for conformances reached from the overridden one through edges
   (overriding an edge's source B must keep `trait C: A[Item = I64]` true
   for the A derived by `impl B as A`); applied after the second review. Rejected
   alternative: allow it and let `K#E` lose `Sub`, which would break
   "a view keeps the conformances of its base".
   Why: a generic body derives edge-reached conformances from its bound
   without seeing extensions; only if they cannot be replaced does the body's
   derivation equal the term's conformance. A direct impl is reachable from a
   bound only through `where T: A`, which reads the term.
   Later relaxation is additive (today's errors become valid), but an
   override of an edge-reached conformance would have to keep the associated
   bindings bodies derive through the edge, and existentials would have to
   carry edge-derived witnesses captured at erasure (bare edges out of P are
   closed in P's dependency closure). The user judged demand low.
3. Several extensions. When a formed view set contains two extensions that
   both provide the same conformance, the term is rejected where the set is
   formed (use site), like the existing per-view-set cycle check.
4. The term decides. `T := K#E` uses `K#E`'s conformance in every body.
   With 2, a conformance a body derives from its bound through an edge is
   always the term's conformance, so the two never differ.
5. Generic bodies use edges like supertraits (revised 2026-12-21; replaces
   "no reduction through edges"). Methods, projections, `for` and callee
   `where` clauses may use edge-derived conformances, and projections through
   an edge reduce to the edge's binding: under
   `where T: Iterator[Item = I64]`, `for x in it` gives `x: I64` through the
   core `impl Iterator as Iterable`. `any P` likewise uses bare edges out of P
   computed from P's witness (spec 08's `probe` becomes valid; user,
   2026-12-21); edges inside extensions are not visible through `any P`.
   Spec 08's existential paragraph changes accordingly: `any P` uses P's
   witness, its supertraits and conformances reached by bare edges out of P;
   `trait P: Q` (each conformer implements Q) and `impl P as Q` (the edge
   gives every conformer Q) are both usable through `any P`.
   `p#E` on `p: any P` stays an error (decision 6), and the spec states why:
   it would form `H#E` for the hidden type H, which no site ever writes
   concretely, and H may come from a module the use site cannot see (a
   downstream `impl R as Q` with `K: P`, `K: R` collides with E's
   `impl P as Q` in `K#E`, but neither the body nor the boxing site
   `use(p: k)` can detect it; only a runtime check could). To use Q, box
   `k#E` into an existential that includes Q (`trait PQ: P, Q`, `any Q`) or
   take a generic `T` and pass `k#E` (`T := K#E`). A view on the hidden type would also not be
   `(any P)#E`, a view on the existential type itself.
6. Type parameters and extensions do not combine (revised 2026-12-22, user;
   replaces "a body declares `T#E` in the signature"). No type term that
   contains a type parameter, an abstract associated projection or the
   abstract `Self` of a trait, edge or trait-subject body carries an
   extension set, anywhere: signatures (`x: T#E`, `-> Array[T#E]`), bodies
   (`x#E`, `x#!E` on such values), annotations, generic type fields
   (`Set[T#ById]`), explicit type arguments, and `Array[T]#E`. Existential
   values cannot take `#Ext` either (`p#E`). Extensions flow through type
   parameters only as part of concrete types written elsewhere
   (`g(x: k#E)` binds `T := K#E`; `Array[K#E]`). No exception (revised
   2026-12-22 after the third review, user): `self#!E` is written only where
   `self`'s type is concrete (`impl K` in E, where `self: K#E` contains no
   type parameter, so the rule already allows it and an override can call
   the method it shadows). In a trait-subject or generic-type-subject impl
   of E it is unsound: the bound `Self: N` may come from E itself, so
   removing E can drop the very conformance the body relies on, or change
   associated types E overrides. Inside E's impls `Self` is implicit, not
   written: for a type subject it is the subject with E (other extensions on
   the caller's term are invisible), for a trait subject it is the term the
   impl applies to, known only through the bound; either is part of a
   concrete term judged where written.
   Coexistence ban (same revision, user): one extension cannot contain both
   an impl whose subject contains a type parameter (`impl[T] Box[T]`) and an
   impl that may override, for a subject that subject can match, a bare
   direct conformance (a type-subject `impl Box[I64] as P` over the bare
   `impl[T] Box[T] as P`, or an edge `impl M as P` that may reach such a
   subject). The generic body would read `Box[T]#E`'s P as the bare one
   (`Item = T`), which is wrong for `Box[I64]#E` (Rust specialization has
   the same problem). It is a declaration error at the extension; splitting
   the impls into two extensions is sound because a type-subject body never
   sees other extensions. Rejected: keep projections of possibly overridden
   traits opaque in such bodies (sound, but the natural body stops
   compiling for a reason that is hard to see). To use an extension's additions generically, put them in a
   trait inside the extension (`extension X { impl Iterator as Chunks {…} }`)
   and bound on it (`where T: Chunks`, called with `list#X`).
   Why (user, 2026-12-22: generics and freely attachable/removable
   extensions do not fit together): a body adding E to `T := K#F` forms
   `K#F#E`, which neither the declaration (does not know F) nor the caller
   (does not see E) can judge; a signature `T#E` where E overrides one of
   K's conformances makes the bounds and projections of `T` false for
   `T#E` (`where T: P[Item = I64]`, `x: T#E`, E overriding K's P with
   `Item = String`). Lost: inherent-style extension methods on a trait are
   usable only on concrete terms; a signature cannot relate two views of
   one base type (`Set[T#ById] -> Set[T#ByName]`); a function cannot demand
   a specific extension, only a trait. Later relaxation is additive (allow
   `T#E` with a call-site check that `K#E` keeps `T`'s bounds).
   Considered and rejected: one subject per extension (removes in-bundle
   cycles and mixed-subject false positives, but override, multi-extension,
   bare-edge and implicit-replacement problems all involve single impls);
   keeping `self#!E` for abstract or generic subjects (unsound, see above).
7. Trait views (`#P`) are unaffected by 6: they add no edges.
8. One check, run as early as its inputs exist (user, 2026-12-21). All
   collision and override checks (1-3, the override rules of 2, and the
   per-view-set cycle check) are one judgment: build a term's conformance
   table (subject plus extension set) and check that each trait instance has
   one conformance and the override rules hold. With decision 6 every term
   that carries an extension set is concrete and written at some site, so
   the judgment is exact there. It runs at the earliest place its inputs are
   known: (1) the type's owner module for the bare term (bare paths;
   conditional and generic overlaps use the conservative structural check of
   decision 1), (2) the extension declaration, (3) every site that writes an
   extension set (value views, annotations, signatures, generic arguments),
   for combinations and for declarations not visible at (1) or (2).
   Substituting a type argument into a signature forms no new set
   (`T := K#E` only carries `K#E`, already judged where written).
   At (2) (revised 2026-12-22, user; review finding 5): type-subject impls
   (`impl K as A`) are judged exactly against what is visible there; an
   impl whose subject is abstract (`Self` of `impl B as A` or `impl B`)
   is rejected only for what fails for every subject it can apply to (a
   cycle inside the bundle; an edge into a trait every conformer of B
   already reaches by a bare edge, such as a second `B -> A`). Combinations
   that fail only for some subjects (E's `impl P as Q` beside a visible bare
   `impl R as Q`; `impl Iterator {…}` beside `impl MyList as Iterable`) are
   judged at (3) when a term such as `k#E` is written, since the extension
   is applied explicitly and only terms conforming to both are affected.
   Placement only changes when an error is found; what is an error is
   decided by the judgment.

## Scope (deliverables)

- Spec text: chapter 09 (path conflicts become declaration errors; remove or
  rewrite the "trait-to-trait conflicts are resolved by `#`" section, the
  "a unique `#` always exists" claim and the shared-body paragraph on
  chain-middle ambiguity; extension override and collision rules; no extension
  sets on terms with type parameters, `self#!E` in an extension's impls;
  the cycle check's formation sites), chapter 08 (the `any P` / `#P` example near the existential
  call rules; associated projections through edges are abstract in bodies;
  "witness grounds fixed at declaration" restated as "the term's unique
  conformance"), chapter 06 (instantiation does not change meaning, restated
  with 4 and 5).
- A decision record in the spec repository's `decisions/` (bilingual) with
  the rationale, the rejected alternatives (strict root model with hidden
  roots in type identity; Swift's current model without per-term coherence;
  call-site rejection of overriding views; the alternatives listed under
  "Owner discussion after the review") and the Swift comparison (Swift bans overlap
  for the same reason, SE-0143, conformances.tex "Coherence").
- Remaining role of `#P` as a path selector: list each spec and compiler use
  (com-4k31, com-3jtd, com-z05k touch view-path selection) and state whether
  it survives (method-source selection stays).
- Read chapter 09 end to end after the change (large reversal).

## Excluded

Design updates: com-eetl (source-side checks and view formation) and
com-uyag (instantiation contract). Compiler implementation: com-958x (declaration checks 1-2), com-rov3
(override resolution and collisions 3-4 for concrete terms), com-sc6a
(abstract edge projections 5), com-d0na (rejecting extension sets on type-parameter terms, 6), and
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
