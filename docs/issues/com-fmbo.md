---
id: com-fmbo
status: open
deps: [com-uyag, com-ghw0]
links: []
created: 2026-12-20T09:23:55Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [frontend, generics, projection]
---
# Instantiate abstract member proofs from the instance environment's roots


## Contract

[Instance substitution through root evidence](../design/types-and-evidence.md#instance-substitution-through-root-evidence):
an abstract proof (AssumedBound, AssumedSupertraitPath, the root of an
AssumedTraitPath, TraitSelf) is instantiated by reading the root the instance
environment holds for its premise and grounding the retained edges. The
concrete terminal witness is the one the root determines; static dispatch adds
no selection. First-concrete admission remains only for a derivation through
a trait-subject edge whose uniqueness the abstract source could not establish.

## Problem (found by the com-uyag inventory)

`instantiateStaticMemberProof` (src/Codegen/Mono/Call.pw) sends AssumedBound,
AssumedSupertraitPath, AssumedTraitPath roots and TraitSelf to
`instantiateBoundProof`, which runs `queryTraitPatternProof` with
MemberDispatch on the concrete receiver and no assumptions: a fresh selection
for every abstract member call, operator or iteration over a bound. The
caller's root (`InstanceEnvironment.constraints`, admitted with SourceAdmission)
is ignored there, although `replayDeclarationAssumption`
(src/Codegen/Mono/InterfaceEvidence.pw) already reads it for declaration
assumptions: two competing authorities for the same fact.
`rebaseInterfaceBound` (InterfaceEvidence.pw) also reaches
`instantiateBoundProof`.

## Scope

Those cases read roots (through the reader com-ghw0 establishes for
projections, `readRetainedCallableConstraint`, `environment.proof`, the
conformance's saved supertrait rows and retained trait paths).
`checkFirstConcreteSourcePath` stays as first-concrete admission of
trait-subject derivations, checks the recorded derivation, fails on
ambiguity and is read afterwards like a root. Remove `instantiateBoundProof`'s
search for every other case.

## Scenarios

Abstract member call, operator and iteration over `where G: P` with a
concrete caller; supertrait member (`G: Sub`, member of `Super`); trait-self
call inside a provided body; module-internal conformance supplied by a
caller in another module (unverified whether today's search misses it:
record RED or GREEN on the pre-change candidate); trait-subject derivation
that is unique and one that is ambiguous for the concrete subject (existing
diagnostic preserved); missing and foreign roots rejected.

## Completion

No member-dispatch search outside first-concrete admission (structural
check); scenarios with meaningful assertions; normal suite, ASan, self-host
median within the goal ceiling; independent review.
