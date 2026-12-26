**English** | [Português](../pt-BR/adr/0008-simulated-matches-only.md)

# 0008: Only simulated matches, with invented champions

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 replaced the original data with simulated matches. Its champions were very uneven, so 70% accuracy was close to the best possible in that world. The number described the simulation, not the method.

Riot Games publishes a [policy for fan projects](https://www.riotgames.com/en/legal) and [rules for developers](https://developer.riotgames.com/policies/general). The first one does not allow logos and trademarks without a licence, and asks for a notice. The second one asks for its own services as the source of data, and does not allow alternatives to the official ranking of players.

## Decision

- Simulate all matches. No match data, picture, logo or champion name of the real game is used.
- The 30 champions have names of minerals.
- State the assumptions: spread 0.12, drift 0.03, pair effects 0.04, side advantage 0.1, all on the logit scale.
- Report the ceiling beside every score, so the reader sees what the assumptions allow.
- Rate champions only, never players.

## Why these values

At a spread of 0.12, a champion one step over the average wins 53% of its matches, and the best possible accuracy is near 58%. Do and others (2021) report that most forecasts made before the match reach 55% to 60%. The choice is plausible, not measured.

## Options refused

- A public data set: the licence of an uploader does not settle the rights of the game company. It would also hide the truth that the recovery test needs.
- Keep the old world: its ceiling made the task look easy.

## Consequences

- No conclusion about the real game is possible.
- The known truth allows tests that real data cannot give: coverage, ceiling and the ranking trap.

## Time to change

When somebody registers a product with the official programme and wants to use real matches. `assemble()` is ready for the tables; the evaluation needs the change described in [0006](0006-time-order-and-proper-scores.md).
