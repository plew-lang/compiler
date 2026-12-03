---
id: com-wqb7
status: open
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
