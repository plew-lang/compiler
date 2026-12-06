---
id: com-wqb7
status: closed
deps: []
links: []
created: 2026-12-03T10:27:26Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Preserve typed receivers of generated associated forwarding calls

## Contract and reproduction

Lowering creates associated forwarding calls with a type receiver and an
explicit selected declaration. `lowerViaBody` in
[`Lower/Impl.pw`](../../src/Codegen/Lower/Impl.pw) records
`SyntheticCallKind.Ordinary` with `receiverIsType=true` for an ordinary
associated method forward. [`recordSyntheticTypeReceiver`](../../src/Codegen/Resolve/Record.pw)
currently rejects any typed synthetic receiver except Factory.

The adopted ordinary suite `20261127T121111-test-c32d9f` passed the following
fixtures. The Nov 30 and Dec 2 suites failed on unchanged fixture sources.
Direct AOT emission with the fixed `01087470f` compiler produces exit 1
and `synthetic type receiver has an invalid operation` for each:

- `trait_default_forwarding_binders`
- `trait_default_trait_subject_associated`
- `trait_subject_associated_unit_forwarding`
- `trait_via_forms`

## Completion

Align the generated receiver-role contract from lowering through source
recording, retention of the selected callee, and final instantiation. Keep
validation of exact factory construction heads and reject inconsistent
kind/receiver/provenance. Verify the four existing forwards, a legitimate
factory and an invalid-role control, including final callee and runtime
output. Obtain independent review and reconcile the fixed ordinary suite
under [met-wxn1](met-wxn1.md). No language-rule change or fallback lookup.

## Repair and controls

The lowerer records the exact associated forwarding origin for both authored
`via` and callable-form adapters. Record validates it before interpreting the
qualifier, including the role, expression serial, current owner, receiver,
and exact preselected declaration and conformance. Authored `via` retains
its ordinary source selection. The factory branch retains construction-head
admission. Final call preparation keeps the existing binder and conformance
checks and consumes the selected operation.

Independent review found and verified fixes for in-conformance target
replacement and a role bit that could skip verification. The private
call-inference profile checks each invalid input at the real Record entry.
The extra lookup is bounded per method expression when the source has an
associated forwarding origin.

Formal `08c4c5bfc` run `20261203T130638-self-host-3a3ece` reached
generation 2 with unchanged inputs (8.381006 s median, eight-and-a-half-second
phase threshold met). The fixed compiler passed check, native AOT and JIT
for all four previous failures, two other via fixtures and four factory
fixtures; AOT also passed the existing callable-form source identity control.
The private call-inference profile matched the expanded golden, including
individual forged target, role, receiver, serial and owner controls.
The later exact fixed-point carrier for `6973b554c` passed check, linked AOT,
and ORC on the four original failures. Its ordinary suite
`20261203T234343-test-fe087c` also serves `com-fd9p`. The final integrated reconciliation is recorded below.


## Authored associated forwarding across trait subjects

The independent review of the previously verified family found a missing
authored route. The exact `c24dc1046` formal carrier rejects
`trait_subject_associated_via` during receiver recording, in both Check
and ORC. The same lowering adapters supplied the canonical Self term
to the declaration and a raw zero term to the synthesized type qualifier.
The terminal Record validation is correct to refuse inconsistent origin.

Compute the canonical lexical receiver once in both Lower adapters.
Use it for declaration and synthetic body, and derive the forwarding
origin's receiver from the registered declaration. Verify both concrete
and generic invocation of the conferred associated witness, plus the
previous four via, valid factory, and invalid-origin controls. Keep ABI
receiver-free and preserve exact published selected operation.

## Resolution

The final `55bc7cd87` product fixes the producer in both Lower adapters.
The witness and synthetic qualifier share the canonical lexical receiver.
The ABI probe checks the term and owner across all three saved records
and confirms that the associated function takes no value receiver.
The new public fixture outputs 42 through both concrete and generic calls.
A direct Value AST probe also lowers the conformance and prepares its
forwarding body successfully.

The [integrated verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/forwarding-and-callable-premise-verification.json)
records the independent final review, generation-2 fixed point at 8.249764 s,
the warm same-input comparison, the existing forwarding controls, and
optimized AOT of the new fixture and `callable_form_source_identity`.
The unchanged dependent receiver refusal in `trait_via_projected_receiver`
belongs to the receiver-admission work in [com-3jtd](com-3jtd.md).
The parent's whole-suite reconciliation remains required.
