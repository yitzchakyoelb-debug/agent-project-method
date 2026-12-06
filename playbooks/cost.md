# Cost

## Headline number
**Tokens (and minutes) per counted unit**, where the unit is what the owner cares about, counted by one fixed
script (not by the agent that produced it). Report it every run with its trend. Secondary: blocked share of
closed items, pass share per pipeline stage, LLM share of work.

## Budgets
- Per run: every tool-builder brief carries a budget line; interactive runs are stopped automatically at 2x budget;
  batch workers over threshold are flagged, not killed (killing throws away paid work).
- Per agent, rolling window (e.g. 6 h): input tokens or spend over a threshold -> flag with its counted output.
- The same checks apply to the manager and the improvement agent themselves.
- Each flag is judged "justified vs the same-type norm" (most output per unit among peers = justified).
  Unjustified -> mistake book entry + a mechanical fix (lower model tier, lower priority, a gate).

## Metric semantics (check before using a number as a bar)
- Cost/usage fields that are **cumulative per session** must be taken as the max per session, never summed per
  result line. Summing produced a 17x overestimate and two wasted investigations built on it.
- Thread-level usage is cumulative; killed runs may log zero. Use per-run deltas.
- A threshold that can never fire (e.g. "uncached input > X" when 97% is cached) is not a guard. Check the observed
  distribution before setting one.
- Rows that are artefacts of your own controls (e.g. soft-stopped runs counted as failures) skew pass shares;
  accept or filter explicitly, in writing.
- One script computes all headline numbers; every report quotes it. Hand sums in reports are banned.

## Model allocation (daily)
Table per agent x task type: model and effort, runs, tokens, counted results, tokens per result, redone work.
Too strong = money wasted on mechanical work; too weak = work redone. Mechanical verification rarely needs the
strongest tier. Never run tool builders on the manager's model pool: when they drain it, the manager goes down.

## Lessons
- 2026-12-06 When tokens per touched item fall but tokens per new item stay flat, the effort has moved to re-proving old items; track both numbers, not one.
