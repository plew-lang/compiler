---
id: com-ujmx
status: open
deps: [com-604k, com-uk1h, com-u0m8, com-qnyl, com-0oxy, com-ao7z, com-042v, com-vy62, met-b2la, com-yr1o, com-ej0z, com-qzpm, com-8j0w, met-b04w, com-mnsx, met-nm1w, com-5n4i, met-op15, met-c58b, com-uutc, com-tn1m, com-b1ro, com-2z5l, com-tijs, com-nkoa, com-lm8j, met-30q7, com-xkcb, com-nkn6, com-7ebd]
links: []
created: 2026-12-12T19:23:44Z
type: epic
priority: 3
assignee: Koji Murata
tags: [planning]
---
# Triage deferred feature and optimization work after main integration


## Purpose

Anchor deferred work that no phase plan owned, so it is decided rather than
forgotten. The children are unimplemented features, mixed parents' remainders,
retained boundary audits and conditional optimization owners collected in the
2026-12-13 issue triage. This epic depends on [com-604k](com-604k.md): start it
when main integration is complete, as the
[progress plan](../../../agents/compiler-design-progress.md) directs, before
selecting new feature work.

## Completion

Every child is either scheduled under the phase or epic that will do it (a real
tk dependency), closed with the reason, or kept here with a written start
condition. New deferred issues created before then join this epic instead of
being left without an owner. Mixed parents whose current subset is already
routed under com-604k keep only their remainder here; any child may be pulled
into phase-five cross-checking if a current defect is evidenced. Before closing
this epic, create the next deferred-work triage epic and point the progress plan
and the issue README at it.
