**English** | [Português](../pt-BR/adr/0007-no-pair-effects.md)

# 0007: No pair effects in the adopted model

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Two champions can help each other, and one can counter another. For 30 champions this means 870 more effects. Real games have several times more champions, and pairs grow with the square of that number.

## Decision

Keep one strength for each champion. The pair model stays in the code as a rival, and it is tested in every run.

## Evidence

- In the main season pairs improve log loss by 0.0008 (interval 0.0002 to 0.0013). Knowing the truth would improve it by 0.0077.
- Accuracy does not improve.
- With 300 matches per patch, pairs made the forecast worse on average (0.0006), and much worse in one of four worlds (0.0027).
- With 1,000 matches per patch, pairs helped in all four worlds.

## Options refused

- Adopt the pair model because the difference is significant. Significant is not the same as useful: it is a tenth of the possible gain, and nobody can read 870 numbers.
- A neural network over drafts, as in NeuralAC. It needs far more matches, and it gives no simple interval for each champion.

## Consequences

- The intervals of popular champions are too short, because pair effects leak into the strengths. This cost is measured and written in the limits.

## Time to change

When a test in time order shows a gain that changes a decision, or when the question is about pairs.
