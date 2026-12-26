# 0001: One row per match

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

With one row per player and ban, rows of one match fell on both sides of the split and accuracy was not real.

## Decision

Build one row per match and split by match.

## Options refused

- One row per player with a grouped split: valid, and answers a different question.

## Consequences

- Fewer rows and an honest score.

## Sources

- Kaufman, S., Rosset, S., Perlich, C. and Stitelman, O. (2012). Leakage in data mining: formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4). [Link](https://doi.org/10.1145/2382577.2382579)
