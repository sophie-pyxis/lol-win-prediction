"""Judge chances against results, always with an interval.

What it does: log loss, Brier score, accuracy, paired differences and the reliability curve.
Who calls it: study.py, for the test patches only.
What it returns: small records with a value and its 95% interval.

    chance + result -> loss per match -> mean +- 1.96 standard errors -> Estimate(value, low, high)
                            |
                            +-> loss A - loss B on the same match -> a much sharper comparison
"""

# NamedTuple gives the three numbers names without a class body.
from typing import NamedTuple

# Vectors of losses, one value for each match.
import numpy as np

# The shared name for arrays of real numbers.
from lol_win.matches import Floats

# The same 95% rule as everywhere, and the learning step reused for the calibration line.
from lol_win.ratings import Z95, Belief, learn


# A number without its interval invites a wrong decision.
class Estimate(NamedTuple):
    """A value with the ends of its 95% interval."""

    # The best guess.
    value: float
    # Lower end of the interval.
    low: float
    # Upper end of the interval.
    high: float


# Every score of this study is an average over independent matches or worlds.
def mean(values: Floats) -> Estimate:
    """Return the mean of independent values with its normal 95% interval."""
    # The average itself.
    centre = float(values.mean())
    # The average of many values follows a normal curve, whatever the single values look like.
    margin = Z95 * float(values.std(ddof=1)) / len(values) ** 0.5
    # The interval is symmetric around the mean.
    return Estimate(centre, centre - margin, centre + margin)


# The main score: it is smallest for the true chances and punishes false certainty.
def log_loss(chance: Floats, won: Floats) -> Floats:
    """Return the logarithmic loss of each match."""
    # Only the chance of what really happened counts.
    return np.asarray(-np.log(np.where(won == 1.0, chance, 1.0 - chance)), dtype=np.float64)


# The second score, easier to explain: a squared distance.
def brier(chance: Floats, won: Floats) -> Floats:
    """Return the squared distance between chance and result for each match."""
    # Zero is perfect and a fair coin gets 0.25.
    return np.asarray((chance - won) ** 2, dtype=np.float64)


# The popular score, kept because readers ask for it.
def hits(chance: Floats, won: Floats) -> Floats:
    """Return 1 for each match where the favourite won."""
    # It cannot tell 51% from 99%, so it is never used to choose a model.
    return np.asarray((chance > 0.5) == (won == 1.0), dtype=np.float64)


# The closest anyone can come to the right answers, given the true chances.
def ceiling(truth: Floats) -> float:
    """Return the expected accuracy of somebody who knows every true chance."""
    # Such a person always names the favourite, and the favourite still loses often.
    return float(np.maximum(truth, 1.0 - truth).mean())


# One point of the reliability curve.
class Bin(NamedTuple):
    """Matches with similar chances: what was promised and what happened."""

    # Average chance given by the model.
    promised: float
    # Share of matches that blue really won.
    happened: Estimate


# Do matches with "60%" really end in a win 60% of the time?
def reliability(chance: Floats, won: Floats, bins: int = 10) -> list[Bin]:
    """Return groups of equal size, from the lowest to the highest chance."""
    # Sorting first gives groups of equal size, so each interval has the same weight.
    order = np.argsort(chance, kind="stable")
    # One point for each group.
    return [Bin(float(chance[part].mean()), mean(won[part])) for part in np.array_split(order, bins)]


# One number for the whole curve.
def slope(chance: Floats, won: Floats) -> Estimate:
    """Return the calibration slope: 1 is right, under 1 means that the model exaggerates."""
    # Two columns: a constant, and the logit that the model gave.
    table = np.column_stack([np.ones(len(chance)), np.log(chance / (1.0 - chance))])
    # A very wide belief lets the data decide alone.
    fitted = learn(Belief(np.zeros(2), np.eye(2) * 1e4), table, won)
    # The second effect is the slope.
    centre, margin = float(fitted.mean[1]), float(fitted.margin()[1])
    # The same form as all other scores.
    return Estimate(centre, centre - margin, centre + margin)
