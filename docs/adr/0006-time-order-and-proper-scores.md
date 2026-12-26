**English** | [Português](../pt-BR/adr/0006-time-order-and-proper-scores.md)

# 0006: Test in time order and judge by log loss

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 shuffled the matches and kept 25% for the test. A model could learn from patch 12 and be tested on patch 3. Its baseline, "the most common side", was read from the answers of the test. The main score was accuracy, without an interval.

## Decision

- Forecast each patch from earlier patches only.
- Learn on patches 1 to 3, choose settings on 4 to 6, report on 7 to 12.
- Judge by log loss, with Brier score and accuracy beside it. All have 95% intervals.
- Compare models by the difference on the same match. This removes most of the luck.

## Options refused

- A shuffled split: it hides 0.0017 of log loss here (interval 0.0006 to 0.0028).
- Accuracy as the judge: it treats 51% and 99% as the same answer.
- Bootstrap intervals: with 9,000 independent matches the normal interval is enough, and it is repeatable without a seed.

## Consequences

- Half of the season is used for the test, so the settings rest on three patches only.
- The first patches have weak forecasts. This is true in real life as well.

## Time to change

With real data the same players return, so matches are not independent. Then resample players or days, not matches.
