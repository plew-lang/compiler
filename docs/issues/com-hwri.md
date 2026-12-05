---
id: com-hwri
status: closed
deps: [com-fatn]
links: []
created: 2026-12-05T06:17:54Z
type: task
priority: 1
assignee: Koji Murata
parent: com-isam
tags: [frontend]
---
# Remove newtype from the language specification and compiler contracts

Remove the declaration, grammar, terminology, inherited behavior, and the special `as` rule from the specification. Read the complete specification to catch cross-chapter dependencies. Include the [bilingual decision record](../../../spec/decisions/remove-newtype.md) in the same spec commit. Update affected compiler design contracts and the meta [grammar](../../../agents/grammar.md) and [semantics](../../../agents/language-semantics.md) indexes without weakening surviving guarantees.

## Acceptance Criteria

The current spec and its book navigation contain only supported rules. Active design contracts describe surviving paths and have no dangling link to the deleted chapter. Decision rationale lives in spec; historical evidence remains traceable without requiring live links to the old chapter.

## Verification

Removed the declaration chapter and active contracts, retained the diagnostic specification IDs and existing chapter URLs, and added the bilingual decision. Independent review checked surviving conformance and forwarding contracts and checked 727 documentation links. The rebuilt book contains no removed chapter or search entry.
