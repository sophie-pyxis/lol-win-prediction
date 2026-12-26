"""Estimate the strength of each champion patch by patch, with its uncertainty.

What it does: learns from past patches, predicts the next one, then learns from that one too.
Who calls it: study.py, for every model in the comparison, and the tests.
What it returns: for each patch, the chances given before its results were read, and the belief used.

    belief before patch t --+--> chance for the matches of patch t  (no result of patch t was seen)
            ^               |
            |               +--> learn() with the results of patch t --> belief after patch t
            +---- drift: a little doubt is added, because the game changed ----+
"""

# Small frozen records hold the settings and the beliefs.
from dataclasses import dataclass

# All the mathematics is matrix work of moderate size.
import numpy as np

# The clean matches and the names of the array types.
from lol_win.matches import Floats, Ints, Matches

# The pairs of positions are the same ones that the simulated game uses.
from lol_win.world import CHAMPIONS, MATES, PATCHES, RIVALS, sigmoid

# Before any data, the side advantage is between -1 and +1 on the logit scale with 95% belief.
SIDE_SPREAD = 0.5
# 95% of a normal curve lies within 1.96 standard deviations.
Z95 = 1.96
# Number of different pairs of champions.
PAIRS = CHAMPIONS * (CHAMPIONS - 1) // 2


# Three numbers decide how fast the model believes what it sees.
@dataclass(frozen=True)
class Settings:
    """What the model assumes before it sees any match; study.py picks the values in time order."""

    # How different champions are believed to be: small values pull rare champions to the average.
    spread: float
    # How much a champion may change from one patch to the next.
    drift: float
    # Size of the pair effects; zero means that the model has no pair columns.
    pairs: float = 0.0


# A belief is a whole bell curve, not one number for each champion.
@dataclass(frozen=True)
class Belief:
    """Mean and covariance: first the side advantage, then the champions, then the pairs."""

    # The best guess of each effect.
    mean: Floats
    # Doubt about each effect, and how the doubts are linked.
    covariance: Floats

    # Only differences between champions leave a trace in the results.
    def centred(self) -> "Belief":
        """Return side and champions only, with strengths measured from the average champion."""
        # The pair effects are not shown for single champions.
        size = 1 + CHAMPIONS
        # The identity keeps the side advantage as it is.
        turn = np.eye(size)
        # Taking the average away from each champion removes the part that the data cannot show.
        turn[1:, 1:] -= 1.0 / CHAMPIONS
        # The covariance is turned on both sides, as the rule for linear maps asks.
        return Belief(turn @ self.mean[:size], turn @ self.covariance[:size, :size] @ turn.T)

    # The half width of a 95% interval for each effect.
    def margin(self) -> Floats:
        """Return 1.96 standard deviations for each effect."""
        # The diagonal of the covariance holds the variances.
        return np.asarray(Z95 * np.sqrt(np.diag(self.covariance)), dtype=np.float64)


# The table that links a match to the effects that act in it.
def columns(blue: Ints, red: Ints, pairs: bool = False) -> Floats:
    """Return one row per match: side, champions as +1 or -1, and pair effects on request."""
    # A column of row numbers lets one assignment fill five cells of each row.
    rows = np.arange(len(blue))[:, None]
    # The pair columns are many, so they exist only when they are needed.
    table = np.zeros((len(blue), 1 + CHAMPIONS + (2 * PAIRS if pairs else 0)))
    # The side advantage acts in every match, always for blue.
    table[:, 0] = 1.0
    # A blue champion works for blue.
    table[rows, 1 + blue] = 1.0
    # The same champion on the red side works against it, with the same strength.
    table[rows, 1 + red] = -1.0
    # The simple model ends here.
    if not pairs:
        # 31 columns: the side and 30 champions.
        return table
    # Each pair of champions gets a number, wherever it appears.
    number = np.zeros((CHAMPIONS, CHAMPIONS), dtype=np.int64)
    # Only the half over the diagonal is used, with the smaller champion number first.
    number[np.triu_indices(CHAMPIONS, 1)] = np.arange(PAIRS)
    # A flat index for the row side of each assignment.
    flat = rows[:, 0]
    # Synergy: pairs inside each team.
    for team, sign in ((blue, 1.0), (red, -1.0)):
        # The ten pairs of positions.
        for one, two in MATES:
            # Sort the two champions, so that A with B and B with A share a column.
            low, high = np.minimum(team[:, one], team[:, two]), np.maximum(team[:, one], team[:, two])
            # A blue pair counts for blue and a red pair counts against it.
            table[flat, 1 + CHAMPIONS + number[low, high]] = sign
    # Counter: each blue champion against each red one.
    for one, two in RIVALS:
        # The champions of this duel.
        ours, theirs = blue[:, one], red[:, two]
        # Again one column for each pair.
        place = number[np.minimum(ours, theirs), np.maximum(ours, theirs)]
        # The sign says on which side the smaller number plays.
        table[flat, 1 + CHAMPIONS + PAIRS + place] = np.where(ours < theirs, 1.0, -1.0)
    # 31 simple columns and 870 pair columns.
    return table


# The belief before the first match.
def start(settings: Settings) -> Belief:
    """Return a belief in which all champions are equal and nothing is certain."""
    # Side, champions and, when the model has them, pairs.
    spreads = [SIDE_SPREAD, *[settings.spread] * CHAMPIONS, *[settings.pairs] * (2 * PAIRS if settings.pairs else 0)]
    # No links between effects yet, so the covariance is a diagonal of variances.
    return Belief(np.zeros(len(spreads)), np.diag(np.square(spreads)))


# One learning step; this is logistic regression with a memory.
def learn(before: Belief, table: Floats, won: Floats) -> Belief:
    """Update a belief with the results of one patch (Newton steps, then a normal curve at the top)."""
    # Precision is the inverse of doubt; precisions of old and new evidence can be added.
    trust = np.linalg.inv(before.covariance)
    # Start the search at the old belief, which is already close.
    mean = before.mean
    # The search nearly always ends after a handful of steps.
    for _ in range(20):
        # The chance of each match under the current guess.
        chance = sigmoid(table @ mean)
        # A sure prediction teaches little, so matches weigh p(1-p).
        precision = trust + (table.T * (chance * (1.0 - chance))) @ table
        # Surprise from the results, minus the pull of the old belief.
        slope = table.T @ (won - chance) - trust @ (mean - before.mean)
        # The Newton step jumps to the top of the local parabola.
        step = np.linalg.solve(precision, slope)
        # Move the guess.
        mean = mean + step
        # Newton squares its error at each step, so after a step this small nothing visible is left.
        if np.abs(step).max() < 1e-6:
            # The top was found.
            break
    # The curve at the top gives the doubt that is left (Laplace approximation).
    return Belief(mean, np.linalg.inv(precision))


# The heart of the honest test: predict first, learn later.
def walk(matches: Matches, settings: Settings) -> tuple[Floats, list[Belief]]:
    """Return the chance given to each match beforehand, and the belief after each patch."""
    # One table for all matches; slices of it are used below.
    table = columns(matches.blue, matches.red, pairs=settings.pairs > 0)
    # Filled patch by patch.
    chance = np.zeros(len(matches.won))
    # The belief before the season.
    belief = start(settings)
    # History of beliefs, for the figures and for the simulator.
    history: list[Belief] = []
    # The clock moves in one direction only.
    for patch in range(PATCHES):
        # The matches of this patch.
        now = matches.patch == patch
        # Predict while the results are still unknown.
        chance[now] = sigmoid(table[now] @ belief.mean)
        # Now the results may be read.
        belief = learn(belief, table[now], matches.won[now])
        # Keep what was known at the end of this patch.
        history.append(belief)
        # Copy before the change, because the stored belief must stay as it was.
        covariance = belief.covariance.copy()
        # Only champions change between patches; side and pair effects stay fixed.
        places = np.arange(1, 1 + CHAMPIONS)
        # The new patch makes old knowledge a little less certain.
        covariance[places, places] += settings.drift**2
        # This is the belief that will predict the next patch.
        belief = Belief(belief.mean, covariance)
    # Chances and beliefs, in time order.
    return chance, history


# The famous rival: simple, fast, and without any measure of doubt.
def elo(matches: Matches, gain: float) -> Floats:
    """Return the chance that an Elo rating gives to each match, on the logit scale."""
    # Every champion starts equal.
    rating = np.zeros(CHAMPIONS)
    # Blue has its own small rating.
    side = 0.0
    # Filled patch by patch.
    chance = np.zeros(len(matches.won))
    # The same rule as for the other models: no result of the patch is known at prediction time.
    for patch in range(PATCHES):
        # The rows of this patch.
        now = np.flatnonzero(matches.patch == patch)
        # The sum of five ratings against the sum of the other five.
        logit = side + rating[matches.blue[now]].sum(axis=1) - rating[matches.red[now]].sum(axis=1)
        # All predictions of the patch come before any of its results.
        chance[now] = sigmoid(logit)
        # Elo learns one match at a time.
        for row in now.tolist():
            # The ten champions of this match.
            blue, red = matches.blue[row], matches.red[row]
            # What the current ratings expect.
            expected = 1.0 / (1.0 + np.exp(-(side + rating[blue].sum() - rating[red].sum())))
            # A surprise moves the ratings and an expected result hardly does.
            change = gain * (matches.won[row] - expected)
            # The side rating learns with the same gain.
            side += change
            # The blue champions share the change.
            rating[blue] += change
            # What blue gains, red loses.
            rating[red] -= change
    # The gain is the only setting; Elo never says how sure it is.
    return chance


# The simplest rival uses no draft at all.
def side_only(matches: Matches) -> Floats:
    """Return the share of blue wins in all earlier patches as the chance of each match."""
    # Before the first match, a fair coin.
    chance = np.full(len(matches.won), 0.5)
    # From the second patch there is a history.
    for patch in range(1, PATCHES):
        # Only earlier patches count; the first version looked at the answers of the test here.
        chance[matches.patch == patch] = matches.won[matches.patch < patch].mean()
    # One value for each patch, repeated for its matches.
    return chance
