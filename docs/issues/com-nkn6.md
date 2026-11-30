---
id: com-nkn6
status: open
deps: []
links: [com-yexk]
created: 2026-11-30T08:22:56Z
type: feature
priority: 3
assignee: Koji Murata
tags: [frontend, generics, backend]
---
# Plan direct calls to generic existential requirements

Dynamic existential calls currently retain a trait, slot and interface root.
The LLVM convention has one concrete callable ABI and pointer per slot; it
does not carry a method type-argument vector. See the evidence in
[com-upis](com-upis.md) and the concrete preparation constraints in
[Generics](../design/generics.md#implicit-existential-opening).

Decide how direct generic invocation should record method arguments and checked
conditions, associate them with the concrete descriptor, and select a prepared
typed adapter in AOT and ORC. Preserve hidden Self, declared member restrictions,
ownership, AOT closure and the shared runtime. Compare alternatives before
choosing any new backend protocol. Distinct from passing an existential to a
generic function via implicit opening. This capability has no phase-three
admission dependency.
