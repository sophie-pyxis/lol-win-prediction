"""Prove the properties that the strength model promises.

What it does: checks time order, symmetry, identifiability, rare champions and unseen champions.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    small simulated season -> walk() / learn() -> one property for each test
"""

# Arrays and random drafts.
import numpy as np

# pytest gives the approximate comparison.
import pytest

# The settings that the study chose are close to these.
from lol_win.ratings import Belief, Settings, columns, elo, learn, side_only, start, walk

# The simulated game.
from lol_win.world import CHAMPIONS, NAMES, RELEASE, World, sigmoid

# One set of settings for all tests of this file.
SETTINGS = Settings(spread=0.2, drift=0.04)
# The same with pair effects.
PAIRED = Settings(spread=0.2, drift=0.04, pairs=0.03)


# The most important property of the whole project.
def test_no_forecast_uses_a_result_of_its_own_patch_or_later() -> None:
    """Changing the future must not change any earlier chance."""
    # A small season.
    matches, _ = World(2).play(60)
    # The same season with every result turned round from patch 7 on.
    changed = matches.select(np.ones(len(matches.won), dtype=np.bool_))
    # Rows of the changed part.
    later = matches.patch >= 6
    # Winners become losers.
    changed.won[later] = 1.0 - changed.won[later]
    # Forecasts up to and including the first changed patch must stay the same.
    known = matches.patch <= 6
    # All four kinds of model must follow the rule.
    forecasts = [
        # The adopted model.
        lambda season: walk(season, SETTINGS)[0],
        # The model with pair effects.
        lambda season: walk(season, PAIRED)[0],
        # The Elo rating.
        lambda season: elo(season, 0.005),
        # The share of blue wins; the first version looked at the test here.
        side_only,
    ]
    # One model at a time.
    for forecast in forecasts:
        # A leak would move chances by far more than this rounding room.
        assert np.allclose(forecast(matches)[known], forecast(changed)[known], rtol=0, atol=1e-10)


# The first version said that swapping the teams swaps the answer; a side advantage forbids that.
def test_swapping_the_teams_changes_everything_except_the_side() -> None:
    """The logits of a draft and of its mirror add up to twice the side advantage."""
    # A season with a clear side advantage.
    matches, _ = World(3).play(200)
    # Both kinds of model.
    for settings in (SETTINGS, PAIRED):
        # The belief after the season.
        mean = walk(matches, settings)[1][-1].mean
        # The draft as it was.
        normal = columns(matches.blue, matches.red, settings.pairs > 0) @ mean
        # The same players on the other side.
        mirror = columns(matches.red, matches.blue, settings.pairs > 0) @ mean
        # What is left is the side, twice.
        assert np.allclose(normal + mirror, 2 * mean[0])


# Five picks on each side: a constant added to all champions cancels out.
def test_only_differences_between_champions_can_be_learned() -> None:
    """The level common to all champions stays as uncertain as before, and centring removes it."""
    # Much data, so everything that can be learned is learned.
    matches, _ = World(4).play(400)
    # No drift, so the expected doubt is exact.
    belief = walk(matches, Settings(0.2, 0.0))[1][-1]
    # The direction in which all champions move together.
    level = np.r_[0.0, np.full(CHAMPIONS, 1.0 / CHAMPIONS)]
    # Its variance is still the one of the starting belief: the data said nothing.
    assert level @ belief.covariance @ level == pytest.approx(0.2**2 / CHAMPIONS)
    # After centring this direction is gone.
    centred = belief.centred()
    # No doubt is left in it, because it is zero by definition.
    assert level @ centred.covariance @ level == pytest.approx(0.0, abs=1e-12)
    # The forecasts are the same before and after.
    table = columns(matches.blue, matches.red)
    # Any draft can be used for this.
    assert np.allclose(table @ belief.mean, table @ centred.mean)


# Four wins in four games would give an infinite strength without a starting belief.
def test_a_champion_that_always_won_gets_a_finite_strength() -> None:
    """Perfect separation is held back by the starting belief, and the interval stays wide."""
    # A few drafts in which champion 0 is always blue.
    blue = np.tile(np.arange(5), (4, 1))
    # The other side.
    red = np.tile(np.arange(5, 10), (4, 1))
    # Blue won all four.
    belief = learn(start(SETTINGS), columns(blue, red), np.ones(4))
    # The estimate goes up, but not to infinity.
    assert 0.0 < belief.mean[1] < 0.2
    # Four games hardly reduce the doubt.
    assert belief.margin()[1] > 0.9 * 1.96 * 0.2


# The first version answered for a champion that it had never seen, as if it were known.
def test_an_unseen_champion_has_the_widest_interval() -> None:
    """A champion before its release keeps the doubt of the starting belief."""
    # A normal season.
    matches, _ = World(5).play(200)
    # The belief just before the release.
    belief = walk(matches, Settings(0.2, 0.0))[1][RELEASE - 2]
    # The last name is the new champion.
    assert NAMES[-1] == "Zircon"
    # Nothing is known, so the estimate is the average.
    assert belief.mean[-1] == pytest.approx(0.0, abs=1e-9)
    # And the interval is as wide as at the start.
    assert belief.margin()[-1] == pytest.approx(1.96 * 0.2)
    # Every other champion is better known.
    assert (belief.margin()[1:-1] < 0.8 * belief.margin()[-1]).all()


# The mathematics of the learning step, checked against its definition.
def test_the_belief_sits_at_the_top_of_the_posterior() -> None:
    """At the mean the slope is zero, and the covariance is the inverse curvature."""
    # One patch of a small season.
    matches, _ = World(6).play(30)
    # Table and start of the model.
    table, before = columns(matches.blue, matches.red), start(SETTINGS)
    # The result of the step.
    after = learn(before, table, matches.won)
    # Chances at the new mean.
    chance = sigmoid(table @ after.mean)
    # Evidence and starting belief pull with the same force.
    pull = np.linalg.inv(before.covariance) @ after.mean
    # The two forces are equal.
    assert np.allclose(table.T @ (matches.won - chance), pull, atol=1e-6)
    # The curvature at the top.
    curve = np.linalg.inv(before.covariance) + (table.T * (chance * (1 - chance))) @ table
    # Its inverse is the covariance.
    assert np.allclose(after.covariance @ curve, np.eye(len(after.mean)), atol=1e-4)


# New evidence can only reduce doubt.
def test_more_matches_make_the_intervals_shorter() -> None:
    """After learning, no effect is less certain than before."""
    # The belief before any match.
    before = start(SETTINGS)
    # One patch of matches.
    matches, _ = World(7).play(50)
    # And after it.
    after = learn(before, columns(matches.blue, matches.red), matches.won)
    # True for each effect, with room for rounding.
    assert (after.margin() <= before.margin() + 1e-12).all()


# The belief is a plain record and must not be changed by the walk.
def test_the_history_keeps_each_moment() -> None:
    """Later patches do not overwrite what was known before."""
    # A small season.
    matches, _ = World(8).play(40)
    # The whole season.
    full = walk(matches, SETTINGS)[1]
    # Only the first four patches.
    short: list[Belief] = walk(matches.select(matches.patch < 4), SETTINGS)[1]
    # The fourth moment is the same in both.
    assert np.allclose(full[3].covariance, short[3].covariance, rtol=0, atol=1e-10)
