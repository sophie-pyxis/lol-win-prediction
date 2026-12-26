"""Prove that impossible matches never reach a model, and are never lost in silence.

What it does: damages small raw tables in every known way and reads the report.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    sound tables -> one fault -> assemble() -> match refused with its reason, or JoinError
"""

# Arrays are compared as a whole.
import numpy as np

# pytest checks the expected errors.
import pytest

# The code under test and its types.
from lol_win.matches import JoinError, MatchId, ParticipantId, Tables, assemble

# The simulated game gives sound tables to start from.
from lol_win.world import World, raw_tables


# Two matches on each of twelve patches are enough for these rules.
@pytest.fixture
def tables() -> Tables:
    """Return 24 sound matches as raw rows."""
    # The first value is the matches and the second one the truth, which is not needed.
    return raw_tables(World(1).play(2)[0])


# The good case first: a filter that refuses everything would pass the other tests.
def test_sound_tables_come_back_unchanged() -> None:
    """Writing raw rows and assembling them gives the same matches."""
    # Matches before the trip through raw rows.
    before, _ = World(1).play(2)
    # And after it.
    after, dropped = assemble(raw_tables(before))
    # Nothing was refused.
    assert dropped == {}
    # Every column survived.
    for name in ("patch", "blue", "red", "won"):
        # One name at a time gives a clear message.
        assert np.array_equal(getattr(before, name), getattr(after, name)), name


# The first version checked team mates only.
def test_a_match_where_both_sides_won_is_refused(tables: Tables) -> None:
    """Results must be opposite between the teams."""
    # All ten players of the first match win.
    results = [(person, True) if person < 10 else (person, win) for person, win in tables.results]
    # The match is refused under this reason.
    assert assemble(tables._replace(results=results))[1] == {"results contradict each other": 1}


# Blue is +1 and red is -1, so the same champion on both sides adds up to nothing.
def test_a_champion_on_both_sides_is_refused(tables: Tables) -> None:
    """A mirrored pick must not disappear from the match."""
    # A copy, so the fixture stays sound.
    people = list(tables.participants)
    # The first red player gets the champion of the first blue one.
    people[5] = people[5]._replace(champion=people[0].champion)
    # The match is refused under this reason.
    assert assemble(tables._replace(participants=people))[1] == {"a champion appears twice": 1}


# Ten rows are not ten players.
def test_a_repeated_seat_is_refused(tables: Tables) -> None:
    """Seats must be exactly 1 to 10."""
    # A copy, so the fixture stays sound.
    people = list(tables.participants)
    # Seat 2 becomes a second seat 1.
    people[1] = people[1]._replace(seat=1)
    # The match is refused under this reason.
    assert assemble(tables._replace(participants=people))[1] == {"seats are not 1 to 10": 1}


# A partial load must be visible in the report.
def test_missing_rows_are_counted_by_reason(tables: Tables) -> None:
    """A lost player and a lost result have their own reasons."""
    # The first player of match 0 is missing in both tables; match 1 lost one result.
    broken = Tables(tables.patches, tables.participants[1:], tables.results[1:10] + tables.results[11:])
    # Two matches, two reasons.
    clean, dropped = assemble(broken)
    # Each reason has its count.
    assert dropped == {"seats are not 1 to 10": 1, "a result is missing": 1}
    # The other matches are still there.
    assert len(clean.won) == 22


# This was the error of the very first version: a player key joined to a match key.
def test_a_wrong_key_stops_the_run(tables: Tables) -> None:
    """Results that point to nobody are an error, not a small table."""
    # Keys shifted by a thousand, as from another export.
    results = [(ParticipantId(person + 1000), win) for person, win in tables.results]
    # The message names the problem.
    with pytest.raises(JoinError, match="unknown participant"):
        # The run stops here.
        assemble(tables._replace(results=results))


# A dictionary would silently keep the last one.
def test_repeated_keys_stop_the_run(tables: Tables) -> None:
    """Two results for one player, or two players with one id, are errors."""
    # The first result appears again.
    with pytest.raises(JoinError, match="two results"):
        # One extra row is enough.
        assemble(tables._replace(results=[*tables.results, tables.results[0]]))
    # The first player appears again.
    with pytest.raises(JoinError, match="share one id"):
        # One extra row is enough here too.
        assemble(tables._replace(participants=[*tables.participants, tables.participants[0]]))


# Without a patch the match has no place in time.
def test_a_match_without_a_patch_stops_the_run(tables: Tables) -> None:
    """Time is required, because the evaluation depends on it."""
    # All patches except the one of match 0.
    patches = {match: patch for match, patch in tables.patches.items() if match != MatchId(0)}
    # The message names the problem.
    with pytest.raises(JoinError, match="no patch"):
        # The run stops here.
        assemble(tables._replace(patches=patches))


# Exports come in any order.
def test_the_order_of_the_rows_does_not_matter(tables: Tables) -> None:
    """Reversed tables give the same matches in time order."""
    # The normal order.
    normal, _ = assemble(tables)
    # Every table backwards.
    turned, _ = assemble(Tables(tables.patches, tables.participants[::-1], tables.results[::-1]))
    # Same champions in the same rows.
    assert np.array_equal(normal.blue, turned.blue)
    # The clock never goes back.
    assert (np.diff(turned.patch) >= 0).all()
