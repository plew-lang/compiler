---
id: com-bbsq
status: open
deps: []
links: []
created: 2026-12-31T04:12:20Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-ujmx
tags: [frontend, spec]
---
# Define how a call chooses between a function-typed field and a method of the same name


## Problem

A field of function type and a method can share a name, and spec 05/07/09 do
not say which one `x.name()` calls. "The type's own members come first"
(spec 09) speaks of inherent methods and does not mention fields. The compiler
silently calls a trait's provided method:

```plew
// Btn.pw
pub struct Button { pub val click: fn() -> String }
// Ui.pw, which owns Clickable
pub trait Clickable {}
pub impl Clickable { fn click() -> String { return "Clickable.click" } }
pub impl Button as Clickable {}
pub fn helper() -> String { return "h" }
```

`b.click()` prints the field's result in a module that does not `use` Ui, and
`Clickable.click` once that module adds `use ./Ui only { helper }`
(`plew run`, compiler db415c1b0, 2026-12-31). The conformance above is written
outside Button's module, which spec 15 forbids and the compiler does not yet
reject; the missing priority rule does not depend on that placement.

## Scope

The priority between a function-typed field and a method of the same name, for
inherent methods, trait members and members added by an extension, and the
matching compiler behavior and diagnostics. Which trait members are candidates
at all when a trait's owner conforms a foreign type is decided in
[com-n8s6](com-n8s6.md).

## Completion

Spec states the rule (reject the declaration, prefer the field, or require a
distinct call form), the owner has approved it, and fixtures cover a field
beside an inherent method, a trait method and an extension method.
