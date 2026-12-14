---
id: com-78e4
status: open
deps: []
links: []
created: 2026-12-14T00:13:35Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [frontend, generics]
---
# Read a requirement equation over its own projection without re-entering it


## Problem

A method requirement whose `where` clause equates an associated type of a
conditional conformance with its own projection is refused with the Internal
diagnostic "signature recipe re-entered an active equation" (location line 1,
offset 0), raised in `readAuthoredTypeRecipe` (`src/Codegen/Check/AuthoredTypes.pw`,
a recipe whose memo entry is still `reading`).

```plew
trait Family { type Child }
trait Select { type Value }
struct Wrapper[T] {}
impl[T] Wrapper[T] as Select where T: Family { type Value = T#Family.Child }
trait Source {
    type Item: Family
    fn inspect() where Wrapper[Item]: Select[Value=Wrapper[Item]#Select.Value]
}
struct Element {}
struct Parent {}
impl Parent as Family { type Child = Element }
struct Holder {}
impl Holder as Source {
    type Item = Parent
    fn inspect() {}
}
fn main() {}
```

The gated run fixture `tests/fixtures/run/retained_source_call_predicate_normalization.pw`
(golden `45`) fails the same way in `--check` and `--run`. It first failed at
`d274fab24`; the present message does not exist in the source before
`6a191dc6c` (2026-11-13), so the refusal at the first failing commit had
another text. Five cases of the internal harness
`tests/compiler/frontend/RetainedSourceCallNormalizations.pw` (registered by
com-lcu9) abort on it.

## Guarantee and Scope

The equation `Select[Value = Wrapper[Item]#Select.Value]` is read as the
identity it states: the recipe reader resolves the projection through the
selected conformance without re-entering the equation that is being read, in
requirement signatures and in their implementations. An equation that really
has no solution stays a located Source rejection.

Decision owner: the authored type recipe reader. Path: requirement where
clause -> equation recipe -> projection normalization -> implementation
signature comparison.

## Excluded

Equations between two different projections, which the passing cases of
`RetainedSourceCallNormalizations` and the fixture
`retained_associated_interface_condition` control; the failure domain of the
remaining recipe refusals (com-yeua).

## Completion

RED from the program above in check, AOT and ORC; the run fixture prints its
golden; the five harness cases pass; a self-referential equation without a
solution is still refused as Source; `./validate test`; independent review.
