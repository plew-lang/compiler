---
id: com-lhy1
status: open
deps: []
links: []
created: 2026-12-19T10:13:18Z
type: task
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [verification, performance]
---
# Investigate the cumulative self-host increase since 02729111a

## Question

The formal self-host median rose from 8.442 s (`02729111a`, formal fixed point) to 8.965 s (`6ecd451`), 8.975 s (`d1ec32842`), 9.005 s (`f8220b3ca`), 8.958 s (`9f83215b9`), 9.097 s (`d3195b581`) and 9.049 s (`02debc4a6`); history in meta `evidence/self-host-history.txt`. The only same-source comparison (f8220b3ca against its predecessor, meta `evidence/source-aggregate-facts/w8jx-same-source-timing.json`) showed no compiler slowdown, so that step came from input growth or the environment. The larger step at 6ecd451 and the total since 02729111a are not attributed. agents/validation.md asks that small regressions which accumulate are investigated. Raised by the com-w8jx reviews.

## Deliverables

For each step since 02729111a: same-source alternating comparisons (old and new compiler compiling one fixed source) to separate compiler slowdown from input growth and environment; phase traces for any compiler slowdown found; follow-up issues for causes worth fixing. Record whether the 9.5 s limit needs revisiting (a user decision).

## Excluded

Optimizing anything before attribution.

