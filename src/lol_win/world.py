"""A simulated game in which the true strength of every champion is known.

What it does: invents 30 champions, 12 patches and matches between random drafts.
Who calls it: study.py and the tests, which compare each estimate with the truth.
What it returns: `World.play()` gives matches and their true chances; `raw_tables()` gives raw rows.

    seed -> World(strength per patch, side, synergy, counter, popularity)
                 |
                 +-> play(n) -> drafts -> chance() -> a coin with that chance -> Matches
"""

# combinations lists the ten pairs of team mates.
from itertools import combinations, product

# The generator and the matrix work both come from numpy.
import numpy as np

# The clean form of a match, and the raw form with its typed keys.
from lol_win.matches import TEAM, Floats, Ints, Matches, MatchId, Participant, ParticipantId, Tables

# Names of minerals: thirty champions of an imaginary game, unrelated to any real one.
NAMES = (
    # Ten names, from agate to flint.
    *("Agate", "Amber", "Basalt", "Beryl", "Calcite", "Cobalt", "Coral", "Dolomite", "Feldspar", "Flint"),
    # Ten names, from fluorite to marble.
    *("Fluorite", "Galena", "Garnet", "Granite", "Gypsum", "Halite", "Hematite", "Jasper", "Kyanite", "Marble"),
    # Ten names, from mica to zircon.
    *("Mica", "Obsidian", "Olivine", "Onyx", "Opal", "Pumice", "Pyrite", "Quartz", "Topaz", "Zircon"),
)
# Enough champions to have rare ones, few enough to show all of them in one figure.
CHAMPIONS = len(NAMES)
# About half a year of a game that changes every two weeks.
PATCHES = 12
# Zircon does not exist before this patch, like a champion released in mid-season.
RELEASE = 9
# Pairs of positions inside one team.
MATES = tuple(combinations(range(TEAM), 2))
# Pairs of one blue and one red position.
RIVALS = tuple(product(range(TEAM), repeat=2))


# The logistic curve turns a strength difference into a chance.
def sigmoid(logit: Floats) -> Floats:
    """Map any real number to a chance between 0 and 1."""
    # Adding strengths and then bending the sum keeps every chance legal.
    return np.asarray(1.0 / (1.0 + np.exp(-logit)), dtype=np.float64)


# One object holds the whole truth, and only the evaluation may look at it.
class World:
    """The true strengths, hidden from the models and known to the tests."""

    # The defaults are assumptions, chosen in advance and explained in ADR 0008.
    def __init__(self, seed: int, spread: float = 0.12, drift: float = 0.03, pairs: float = 0.04) -> None:
        """Draw one world; spreads are standard deviations on the logit scale."""
        # One generator for each world makes every run repeatable.
        self.random = np.random.default_rng(seed)
        # Strength on the first patch, then a small random step on each new patch.
        steps = np.vstack(
            # The two parts are stacked in time order.
            [
                # A spread of 0.12 means that a typical champion wins 47% to 53% of its matches.
                self.random.normal(0, spread, (1, CHAMPIONS)),
                # Balance changes move every champion a little.
                self.random.normal(0, drift, (PATCHES - 1, CHAMPIONS)),
            ]
        )
        # The sum of the steps is the strength on each patch, shape (12, 30).
        self.strength: Floats = np.cumsum(steps, axis=0)
        # Blue starts with a small advantage, as a home team would.
        self.side = 0.1
        # A synergy belongs to a pair, so only half of the table is drawn.
        half = np.triu(self.random.normal(0, pairs, (CHAMPIONS, CHAMPIONS)), 1)
        # Symmetric: A with B is the same as B with A.
        self.synergy: Floats = half + half.T
        # A second draw for the effect of one champion against another.
        half = np.triu(self.random.normal(0, pairs, (CHAMPIONS, CHAMPIONS)), 1)
        # Opposite signs: what helps A against B hurts B against A.
        self.counter: Floats = half - half.T
        # A few champions are picked all the time and many are rare.
        self.popularity: Floats = self.random.normal(0, 1.0, CHAMPIONS)

    # The full truth for a draft; no model can beat it on average.
    def chance(self, patch: Ints, blue: Ints, red: Ints) -> Floats:
        """Return the true chance that blue wins each match."""
        # A column index lets each match read the row of its own patch.
        when = patch[:, None]
        # Side advantage plus the difference between the two teams.
        logit = self.side + self.strength[when, blue].sum(axis=1) - self.strength[when, red].sum(axis=1)
        # Every pair of team mates may help or disturb each other.
        for one, two in MATES:
            # Blue pairs count for blue and red pairs count against it.
            logit += self.synergy[blue[:, one], blue[:, two]] - self.synergy[red[:, one], red[:, two]]
        # Every blue champion meets every red one.
        for one, two in RIVALS:
            # The sign is already inside the table.
            logit += self.counter[blue[:, one], red[:, two]]
        # From the logit scale to a chance.
        return sigmoid(logit)

    # Drafts first, then the coin, so the draft cannot depend on the result.
    def play(self, per_patch: int) -> tuple[Matches, Floats]:
        """Simulate the same number of matches on every patch."""
        # The clock: 0, 0, ..., 1, 1, ..., 11.
        patch = np.repeat(np.arange(PATCHES, dtype=np.int64), per_patch)
        # Adding Gumbel noise and sorting picks ten at random, in proportion to popularity, without repeats.
        score = self.popularity + self.random.gumbel(size=(len(patch), CHAMPIONS))
        # A champion that is not released yet can never be among the first ten.
        score[patch < RELEASE - 1, -1] = -np.inf
        # The ten highest scores form the draft.
        picks = np.argsort(-score, axis=1)[:, : 2 * TEAM]
        # Shuffled, or blue would always get the most popular champions.
        picks = self.random.permuted(picks, axis=1)
        # The first half is blue and the second half is red.
        blue, red = picks[:, :TEAM], picks[:, TEAM:]
        # The truth for each draft.
        chance = self.chance(patch, blue, red)
        # The coin: the same draft can win today and lose tomorrow.
        won = (self.random.random(len(patch)) < chance).astype(np.float64)
        # The truth travels apart, so that no model gets it by accident.
        return Matches(patch, blue, red, won), chance


# The study starts from raw tables, so the join and its checks are part of the run.
def raw_tables(matches: Matches, damaged: int = 0) -> Tables:
    """Write matches as raw rows; the first `damaged` ones get one of four faults."""
    # Three empty tables.
    patches: dict[MatchId, int] = {}
    # Ten rows for each match will go here.
    participants: list[Participant] = []
    # And ten results, with the key of the player.
    results: list[tuple[ParticipantId, bool]] = []
    # One match at a time, as an export would do.
    for row, champions in enumerate(np.hstack([matches.blue, matches.red]).tolist()):
        # The match key is the row number.
        match = MatchId(row)
        # The clock is stored once for each match.
        patches[match] = int(matches.patch[row])
        # Ten seats, blue first.
        for seat, champion in enumerate(champions, start=1):
            # Player keys run over all matches, so they look a lot like match keys.
            person = ParticipantId(row * 2 * TEAM + seat - 1)
            # A player wins when the result of blue matches the side of the seat.
            win = bool(matches.won[row]) == (seat <= TEAM)
            # Four kinds of damage take turns; 4 means that the match is sound.
            fault = row % 4 if row < damaged else 4
            # Fault 0: the last player was never loaded.
            if fault == 0 and seat == 10:
                # The match is left with nine rows.
                continue
            # Fault 1: the last seat shows the champion of the first one.
            shown = champions[0] if fault == 1 and seat == 10 else champion
            # The row as the source would send it.
            participants.append(Participant(person, match, seat, shown))
            # Fault 2: the result of the last player is lost.
            if fault == 2 and seat == 10:
                # The player exists but has no result.
                continue
            # Fault 3: everybody won, which the first version accepted.
            results.append((person, win or fault == 3))
    # The three tables, ready for assemble().
    return Tables(patches, participants, results)
