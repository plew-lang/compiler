---
id: com-ghkb
status: open
deps: []
links: []
created: 2026-12-02T02:24:58Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-2p9p
tags: [frontend, diagnostics, verification]
---
# Enforce newline separators between block statements


## Contract and reproduction

Use the shared [Syntax grammar](../design/syntax.md) to enforce the
[statement separator rule](../../../spec/spec/01-basics/01-overview.md#文の区切り)
in block statement lists. A closing brace or the end of an input can end the
final statement where the grammar already permits it. Internal continuations
such as newline after an operator, newline inside parentheses and brackets,
and an `else` belonging to the same `if` must retain their meaning.

The fixed-point compiler from `d72fa6b4`
(`20261201T153634-self-host-4cb42e`) accepts and runs the following input,
which also occurs in [CompilerExecution.pw](../../src/CompilerExecution.pw).

```plew
use @Std/Io only { eprint }

fn status() -> I32 {
    eprint(text: "example\n") return 1I32
}

fn main() {
    status()
}
```

The same-line boundary is between the closing parenthesis and `return`.
At the direct parser's block-list boundary, `parseSyntaxStmtsUntilBrace`
skips any available newlines before reading the next statement. Verify the
reachable block-list and equivalent statement-list entry points. The direct
arena and macro value AST must agree on acceptance and the diagnostic location.
Declaration-list separator rules, syntax changes and general parser recovery
are outside the scope of this task.

## Sequence and completion

1. Add a missing-newline rejection and confirm the old candidate accepts it.
   Build a development compiler with the strict shared Syntax using a frozen
   old carrier. Keep that carrier available throughout migration. Check the
   reject at the second statement, the multiline equivalent, a single
   statement followed immediately by the closing brace, and valid line
   continuations. Exercise both parser entry points.
2. Use the strict candidate's errors to find migration sites. Reuse that
   executable across source-only edits and rebuild from the old carrier
   if Syntax changes. Start with self-host source and its dependencies,
   including the standard library and Syntax. Then check Plew packages,
   compiler fixtures and generators maintained in this workspace. Repair
   generator producers as well as their generated inputs. Preserve
   deliberately malformed fixtures and their intended rejection.
3. Pin the migrated Syntax revision and freeze the migrated inputs.
   Run formal self-host from the old carrier and verify a strict fixed-point
   successor, the targeted Syntax and compiler checks, and the applicable
   normal and generation gates. Promote the carrier or reseed only after
   those checks and independent review. A strict-candidate self-host
   rejection during migration is a discovery step.

Schedule as an independent syntax-input repair. It can run before phase
three finishes and must finish before the existing shared-grammar audit
`com-2p9p` can close.
