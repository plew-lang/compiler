---
id: met-3qrc
status: closed
deps: []
links: []
created: 2026-12-06T12:54:04Z
type: bug
priority: 1
assignee: Koji Murata
parent: com-yeua
tags: [frontend, diagnostics, generics]
---
# Retain owned try propagation refusals


## Contract and observed failure

[Spec 13](../../../spec/spec/03-expressions/13-error-handling.md) defines the
operand Result, the enclosing return and the exact From conversion.
[Body checking](../design/body-checking.md) owns that selection and retains its
facts for later stages. [Diagnostics](../design/diagnostics.md) assigns Source
only when the refusal belongs to an authored operation under an owning request.

The 5494e95610e8 carrier rejects 20 of 24 Check, AOT and ORC invocations
with Unclassified. These are try_on_optional, unused_try_array,
unused_try_generic, unused_try_scalar, try_error_type,
try_from_generic_arg_mismatch, try_from_no_matching_arg and
try_any_error_no_from. The other four are unrequested ORC bodies and pass.
The actual Record producer returns a plain diagnostic after determining that
the operand is no Result, or that its error cannot convert to the enclosing
Result error. This is another producer in the existing com-yeua domain
transport scope.

## Verification and boundaries

- Retain the typed refusal from the authored try checker through the same
  semantic failure observer and terminal/cache paths. Include a known
  incompatible enclosing return, an incompatible operand, and a missing
  exact From. Keep Raw reports and dependency diagnostics distinct.
- Preserve the three diagnostic meanings, location and status, exact same
  error propagation, generic and overloaded From success, and unrequested
  ORC behavior. No new conversion or language rule.
- Exercise actual Syntax and Value lowering, the owner/request identity,
  denied spoofed/foreign operations, retry/drain and absence of a published
  successful try plan after rejection. The Raw entry and checking request
  must use the same semantic producer. Do not classify by message or repeat
  the conversion selection during transport.
- Verify the fixed matrix and neighboring accepted cases through Check,
  linked AOT and ORC, then obtain independent review. Parent owns the
  aggregate gate.

## Closure evidence

Resolved at `51795e066` with native controls through `c20693897`.
[Verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/try-refusal-verification.json)
records 27 agreeing matrix rows, five accepted Check/linked AOT/ORC controls,
generation, and G2 with a median of 8.170960 seconds. The independent reviewer
accepted the revision after the native tests exercised the real active Raw
producer, denied foreign root/session/operand authority, and verified that a
failed `try` publishes no successful plan. The compiler-internal prepared-owner
program passed Check and linked AOT. The aggregate suite belongs to `com-yeua`.
