---
id: met-274w
status: closed
deps: []
links: [com-ijru]
created: 2026-12-07T01:33:24Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-pbzn
tags: [syntax, frontend]
---
# Materialize bare return statements without reading an absent operand

## Contract and RED

[Syntax design](../design/syntax.md) requires direct Syntax and the public
macro Value AST adapter to preserve the same documented grammar and coordinates.
A bare return is a valid statement with no operand.

On the pinned Syntax revision `2c84895121c1d3b72ab0a6c74d13bc5eed7fdd72`,
a native program calling
`parseItem(source: "fn test() {{ return }}", start: 0U64, end: ...)`
aborts with `panic: index out of bounds` (signal 6). The direct source passes
Check and ORC. The Value adapter parses `return 1I64` successfully.
[Reproduction](../../../evidence/rejection-domains/diagnostic-domain-implementation/bare-return-value-ast-probe.json).

`parseSyntaxReturn` publishes a Return node with the operand-present flag off.
`Materialize.materializeStmt` still dereferences the unused expression slot
through `materializeExpr`. A function with no expression leaves that index
outside the expression arena. A populated expression arena can supply an
unrelated expression to the unused payload without making it authoritative.

## Completion

- Materialize a source Return according to its actual optional operand. Keep
  existing Value AST shape and absolute spans. Cover a bare Return in an empty
  expression arena and in a body with an unrelated expression, plus a valued
  Return and nonzero source base. Exercise real `parseItem` and the shared
  materializer, then the compiler's Value return refusal test in met-pbzn.
- Update the compiler dependency pin and lock by the project workflow and
  verify direct and macro-facing paths and the relevant compiler/generator
  gates. Obtain independent review.
- Valid public input is the scope. com-ijru separately owns malformed-input
  recovery and the API failure contract.

## Verification

Syntax `0.1.11-dev.34` retains the operand-present flag and absolute spans.
With compiler pin `25d16c979`, the registered native Value AST test and
the standard build and generator gates passed. The generator suite ran
25 positive and 5 rejection cases with unchanged inputs. Independent review
confirmed the regression and dependency pin.
[Verification evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/bare-return-value-ast-verification.json).
