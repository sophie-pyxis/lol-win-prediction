"""Turn three raw tables into one clean row per match, and count what was refused.

What it does: joins players, results and patches by typed keys and drops impossible matches.
Who calls it: study.py with the simulated tables; a reader with real data would call it too.
What it returns: `Matches`, plain arrays in time order, with the number of matches dropped by reason.

    matches(id, patch) ----+
    participants(id, ...) -+-> assemble() -> Matches(patch, blue, red, won) + dropped{reason: n}
    results(id, win) ------+        |
                                    +-> JoinError when the keys themselves are wrong
"""

# Counter keeps the reasons for each refused match.
from collections import Counter, defaultdict

# Frozen records cannot change between the check and the use.
from dataclasses import dataclass

# NamedTuple is the lightest typed row; NewType gives each key its own type.
from typing import NamedTuple, NewType

# Arrays make the later matrix work short and fast.
import numpy as np

# Names for typed arrays, so mypy can follow them.
from numpy.typing import NDArray

# The first version joined a player key to a match key; two types make mypy refuse that.
MatchId = NewType("MatchId", int)
# The result table is keyed by player, one row for each of the ten seats.
ParticipantId = NewType("ParticipantId", int)
# Probabilities, strengths and outcomes are all real numbers.
type Floats = NDArray[np.float64]
# Champion numbers and patch numbers are whole.
type Ints = NDArray[np.int64]
# Five players on each side, in every ranked match.
TEAM = 5


# A wrong key must stop the run, because it still produces plausible rows.
class JoinError(ValueError):
    """The keys of the raw tables do not fit together."""


# One row of the participants table.
class Participant(NamedTuple):
    """A player in a match, with the champion that was picked."""

    # Unique over all matches; the result table points here.
    id: ParticipantId
    # Shared by the ten players of one match.
    match: MatchId
    # Seats 1 to 5 are blue and 6 to 10 are red.
    seat: int
    # Number of the champion, from zero.
    champion: int


# The raw input, in the shape of the first version of this project.
class Tables(NamedTuple):
    """Three tables as they would arrive from a database or a file."""

    # Which patch each match was played on; this is the clock of the study.
    patches: dict[MatchId, int]
    # Ten rows for each match.
    participants: list[Participant]
    # One row for each player: the key and whether that player won.
    results: list[tuple[ParticipantId, bool]]


# Columns instead of rows, because every model works on whole columns.
@dataclass(frozen=True)
class Matches:
    """Clean matches in time order: row i of each array is the same match."""

    # Patch of each match, never decreasing.
    patch: Ints
    # Five champion numbers of the blue side, shape (n, 5).
    blue: Ints
    # Five champion numbers of the red side, shape (n, 5).
    red: Ints
    # 1.0 when blue won, 0.0 when red won.
    won: Floats

    # Every experiment needs a slice of the history, by time or at random.
    def select(self, rows: NDArray[np.bool_]) -> "Matches":
        """Return the matches where the mask is true."""
        # The same mask on all four columns keeps the rows aligned.
        return Matches(self.patch[rows], self.blue[rows], self.red[rows], self.won[rows])


# All rules for one match live together, so the report and the filter cannot disagree.
def _fault(players: list[Participant], wins: dict[ParticipantId, bool]) -> str:
    """Return the reason to refuse a match, or an empty text when it is sound."""
    # Seats must be exactly 1 to 10; ten rows with a repeated seat are not ten players.
    if sorted(player.seat for player in players) != list(range(1, 2 * TEAM + 1)):
        # A missing row and a repeated row are the same problem for a reader.
        return "seats are not 1 to 10"
    # With signed columns, one champion on both sides adds +1 and -1 and disappears.
    if len({player.champion for player in players}) != 2 * TEAM:
        # In a ranked draft each champion can be picked once in the match.
        return "a champion appears twice"
    # A player without a result means that the match is only partly loaded.
    if any(player.id not in wins for player in players):
        # Guessing the result from team mates would hide the loading fault.
        return "a result is missing"
    # Results must agree inside the team and be opposite between the teams.
    blue_won = wins[next(player.id for player in players if player.seat == 1)]
    # The first version compared team mates only, so "both sides won" passed.
    if any(wins[player.id] != (blue_won == (player.seat <= TEAM)) for player in players):
        # One name covers both kinds of contradiction.
        return "results contradict each other"
    # An empty text means that nothing was found.
    return ""


# The only door from raw tables to the models.
def assemble(tables: Tables) -> tuple[Matches, dict[str, int]]:
    """Return the clean matches in time order and the refused ones counted by reason."""
    # A dictionary gives each result to its player in one step.
    wins = dict(tables.results)
    # A repeated key would silently keep only the last result.
    if len(wins) != len(tables.results):
        # The caller has to repair the source, not the program.
        raise JoinError("a participant has two results")
    # The keys that the results may point to.
    known = {player.id for player in tables.participants}
    # The same rule for the other side of the join.
    if len(known) != len(tables.participants):
        # Two players with one key would share one result.
        raise JoinError("two participants share one id")
    # Results of unknown players are the sign of a wrong key.
    if not wins.keys() <= known:
        # This is how a match key used in place of a player key shows itself.
        raise JoinError("a result points to an unknown participant")
    # Collect the ten players of each match.
    grouped: defaultdict[MatchId, list[Participant]] = defaultdict(list)
    # One pass is enough, whatever the order of the rows.
    for player in tables.participants:
        # The match key is used only here, to group.
        grouped[player.match].append(player)
    # A match without a patch cannot be placed in time.
    if not grouped.keys() <= tables.patches.keys():
        # Without time the evaluation would not be honest, so stop.
        raise JoinError("a match has no patch")
    # Reasons and their counts, for the report.
    dropped: Counter[str] = Counter()
    # Clean matches as (patch, champions by seat, blue won).
    rows: list[tuple[int, list[int], bool]] = []
    # Time order first, then the key, so the result never depends on the input order.
    for match in sorted(grouped, key=lambda key: (tables.patches[key], key)):
        # Seats in order: blue first, then red.
        players = sorted(grouped[match], key=lambda player: player.seat)
        # Ask all rules at once.
        reason = _fault(players, wins)
        # A refused match is counted, never lost in silence.
        if reason:
            # The report shows this number beside the results.
            dropped[reason] += 1
        # A sound match becomes one row.
        else:
            # Seat 1 is blue, so its result is the result of blue.
            rows.append((tables.patches[match], [p.champion for p in players], wins[players[0].id]))
    # The reshape keeps the right form even when no match is left.
    champions = np.array([row[1] for row in rows], dtype=np.int64).reshape(-1, 2 * TEAM)
    # The clock of each row.
    patch = np.array([row[0] for row in rows], dtype=np.int64)
    # Real numbers, because the models subtract probabilities from it.
    won = np.array([row[2] for row in rows], dtype=np.float64)
    # The first five columns are blue, the last five are red.
    return Matches(patch, champions[:, :TEAM], champions[:, TEAM:], won), dict(dropped)
