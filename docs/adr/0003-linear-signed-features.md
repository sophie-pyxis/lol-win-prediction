# 0003: Blue is +1 and red is -1

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

A model that sees two separate sides can give chances that do not add up to one.

## Decision

Use signed picks with logistic regression, which is the Bradley-Terry model of paired comparisons applied to teams.

## Options refused

- Gradient boosting: may find pairs of champions that work together, once there is enough data.

## Consequences

- Each weight is the strength of a champion.
- Team synergy is not captured.

## Sources

- Bradley, R. A. and Terry, M. E. (1952). Rank analysis of incomplete block designs: the method of paired comparisons. *Biometrika*, 39(3/4). [Link](https://doi.org/10.1093/biomet/39.3-4.324)
