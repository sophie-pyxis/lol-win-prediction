**English** | [Português](../pt-BR/adr/0005-dynamic-bradley-terry.md)

# 0005: A belief for each champion, updated patch by patch

**Status:** accepted, supersedes [0003](0003-linear-signed-features.md) | **Architect:** Sophie Pyxis

## Context

Readers want a ranking of champions. A ranking by one number rewards small samples: after one patch the best win rate belongs to a rare champion in 72% of the simulated seasons. The game also changes with each patch.

## Decision

Use the Bradley-Terry model for teams, as a Bayesian filter.

- Each champion has a mean and a variance, and the errors of champions are linked by a covariance.
- The side advantage is a named effect.
- After each patch the results update the belief. Before the next one, a little doubt is added (drift).
- Spread and drift are chosen on patches 4 to 6. The choice was 0.2 and 0.04.

## What the model cannot know

Each match has five picks on both sides, so a constant added to all champions cancels out. Only differences can be learned. The starting belief fixes the level, and every strength is shown against the average champion.

A champion that always won would get an infinite strength without a starting belief (separation). With it, the estimate stays finite and the interval stays wide.

## Options refused

- Logistic regression from a library: no covariance, no drift, one penalty for everything, also for the side.
- Elo: it ties in log loss here, but it gives no interval, and the interval is the product.
- Sampling (MCMC): more exact, much slower, and the curves here are close to normal.
- One model per patch: it forgets everything every two weeks.

## Consequences

- The learning step is short: a Newton search and an inverse matrix.
- Champions without a match get the average and the widest interval, not an error and not a false certainty.
- The intervals hold the truth in 97% of the cases when the game has no pair effects, and in only 86% for popular champions when it has them.

## Time to change

When coverage in simulations with realistic pair effects matters for a decision. Then the pair effects must enter the model, even if the forecast does not improve.
