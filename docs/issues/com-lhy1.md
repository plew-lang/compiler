---
id: com-lhy1
status: closed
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


## Findings (2026-12-19)

Evidence: meta `evidence/self-host-attribution/since-02729111a.json`.

- Formal phase traces: between 02729111a and 6ecd451 every phase grows by
  about 5-7%, with no single phase standing out. Repeated formal runs of one
  revision (8b96770) span 8.37-9.09 s, as wide as the increase itself.
- Fixed conditions (the fixed-point compilers of 02729111a and 02debc4a6, each
  compiling both revisions' src and std, 10 interleaved rounds): 8.151 s to
  8.296 s overall (+1.8%). Compiler effect +0.035 s (noise level; both
  compilers give identical LLVM for the same source); input growth +0.077 s.
- The per-compile harness (`measure-self-compile.sh`) run standalone gives the
  same: 8.07 s to 8.23 s.
- The rest of the formal increase is the measurement condition: the same
  compiler and source take about 0.8 s longer inside a formal self-host run
  (9.05 s) than standalone (8.23 s); at the 02729111a formal run that gap was
  0.37 s. What inflates it (heat or load after the generation builds and
  links, other machine load) is not isolated.

- Steps: the 6ecd451 step was already compared on one source (meta
  `evidence/source-aggregate-facts/kq6m-same-source-timing.json`, identical
  LLVM, 8.5795 s to 8.5505 s) and the f8220b3ca step too (w8jx evidence); the
  remaining steps are bounded by the near-zero endpoint compiler effect.
- Aggregation: +0.035 s is the median of per-round averages; the median of
  the 20 paired differences is +0.069 s. Retired instructions (independent
  review, `/usr/bin/time -l`) give compiler +0.07 G (+0.1%) and input
  +0.75 G (+0.95%) of about 80 G, with equal peak memory (2.94-2.99 GB).
- Formal-run shape: up to 12-13 only the measurement right after the ThinLTO
  link was slow and the median took a fast value (e9837e: 8.96, 8.43, 8.44);
  from 12-18 the second measurement is slow too (23797b: 9.05, 9.15, 8.78),
  while the link time stayed about 310 s. The step follows the date, not a
  revision. A formal run of 02729111a in today's environment was not repeated.

Conclusion: no compiler slowdown accounts for the increase; it is input growth
(small) and the formal measurement environment (most). This meets the
selected goal's stop condition for environment or input growth. Open for a
user decision: whether to change the formal measurement (for example a
cool-down or interleaved baseline before timing) or revisit the limit.

User decision 2026-12-19: keep the formal measurement and the 9.5 s limit
unchanged and continue the met-si6j work.

Independent review 2026-12-19: closable; no contract violation. Its optional
points are folded into the findings above.
