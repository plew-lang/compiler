---
id: met-d7cm
status: closed
deps: []
links: []
created: 2026-12-06T06:08:01Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Infer outer result view arguments after resolving an associated head


## Contract and evidence

Restore the result-context path certified in [com-f18l](com-f18l.md).
A visible equality can ground an associated head without inferring its
receiver. For a provided method that returns `Item#Mark[K]`, match the
outer view against the expected `Value#Mark[Bool]` after the admitted
equality gives `Item = Value`. Only the callee's unresolved `K` is
inferred, and the selected authored outer view must reach the recorded
call and final consumer.

The optimized `97c4f753e` carrier fails the original
`associated_output_expected_result_view` fixture. Check rejects the
generic call with an opaque type mismatch and lazy execution rejects
the reached concrete call because it could not infer the type argument.
Explicit view formation and inferring the same `K` from a new typed
operand both pass and print 42 twice. Keeping contextual completion
but changing the result's head to the already-known nominal `Value`
also passes Check. The native candidate before this change on
`com-f18l` passed the original fixture.

The retained-result pattern in `b669e60ed` switched to the admission's
original lexical shape to preserve rigid replacements. The current matcher
defers the entire associated node and never visits its independently
authored outer view arguments. Confirm the first failing handoff before
implementing. Prepare and interpret the projected head from the existing
selected evidence while keeping the outer callee slots visible to the one
matcher. Keep the final replay and occurrence owner authoritative.

## Acceptance

- Use the existing failing fixture as RED. Verify the two original
  Provided routes, nominal and explicit view controls, and the typed
  operand contrast in Check, linked AOT, and ORC.
- Reject a foreign head/trait owner and a conflicting expected instance.
  Unresolved head projections cannot infer their receiver. The guard
  against inferring a binder inside a fixed caller replacement remains
  intact. Confirm the existing recursive Provided and rank guards.
- Check the retained outer selector and completed arguments at the call
  consumer. A typed binding can independently make the next member call
  work and is not evidence of selector publication.
- Follow [met-y2ec](met-y2ec.md) for the shared result-proposal, actual
  consumer, and performance/independent review gates. No new inference
  rule, no duplicate resolver, and no fallback matching across inconsistent
  owner or evidence.


## Resolution

`d201a8804` keeps a projected head deferred and reads the unique trait
selector on each side of the result proposal before matching its arguments.
The fixed boundaries cover the outer children that can contain caller
binders. The ordinary matcher and Requirement path retain their existing
admission behavior. The completed callable signature must still agree with
the expected result and supply its exact clause proofs before Record
publishes the term, arguments, or selector.

The [verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/projected-result-view-inference.json)
uses fixture revision `c24dc1046`. Both original call kinds and the added
nested fixed-binder controls pass. The private profile reads the actual
Bool substitution and the callee's exact authored selector in both call
expressions. The formally measured `7280c183112e` carrier reached generation-2
fixed point at 8.191929 s and passed the targeted native suite and gen.
Independent final review approved closure. The integrated normal suite
remains part of the parent gate.
