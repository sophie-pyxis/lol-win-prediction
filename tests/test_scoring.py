"""Check the scores against values that can be worked out by hand.

What it does: compares losses, ceiling, bins and slope with known answers.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    known chance and result -> score -> number from a textbook formula
"""

# Small arrays with known answers.
import numpy as np

# pytest gives the approximate comparison.
import pytest

# The functions under test.
from lol_win.scoring import brier, ceiling, hits, log_loss, mean, reliability, slope


# Two matches, one right and one wrong.
def test_the_losses_match_their_definitions() -> None:
    """A forecast of 80% that comes true and one that does not."""
    # The same promise twice.
    chance = np.array([0.8, 0.8])
    # Once blue won and once red won.
    won = np.array([1.0, 0.0])
    # The logarithm of the chance of what happened.
    assert np.allclose(log_loss(chance, won), [-np.log(0.8), -np.log(0.2)])
    # The squared distance.
    assert np.allclose(brier(chance, won), [0.04, 0.64])
    # One favourite of two.
    assert hits(chance, won).tolist() == [1.0, 0.0]


# The interval of a mean has a formula from the first statistics course.
def test_the_interval_of_a_mean_is_the_usual_one() -> None:
    """Half wins in 100 matches give 50% plus or minus about ten points."""
    # Fifty wins and fifty losses.
    found = mean(np.r_[np.ones(50), np.zeros(50)])
    # The centre is one half.
    assert found.value == 0.5
    # 1.96 times the standard deviation over ten.
    assert found.high - found.value == pytest.approx(1.96 * np.sqrt(0.25 * 100 / 99) / 10)


# Whoever knows the true chances still loses often.
def test_the_ceiling_is_the_chance_of_the_favourite() -> None:
    """Chances of 40% and 70% allow 65% of right answers."""
    # The favourite has 60% in the first match and 70% in the second.
    assert ceiling(np.array([0.4, 0.7])) == pytest.approx(0.65)


# The curve must keep all matches.
def test_the_reliability_groups_have_equal_size() -> None:
    """Ten groups in order, whose average is the average of all matches."""
    # A thousand different chances in a mixed order.
    chance = np.random.default_rng(1).permutation(np.linspace(0.1, 0.9, 1000))
    # Results that fit each chance exactly on average.
    bins = reliability(chance, chance)
    # Ten groups were asked for.
    assert len(bins) == 10
    # In this perfect case the promise equals the result.
    assert all(point.promised == pytest.approx(point.happened.value) for point in bins)


# One number tells exaggeration from caution.
def test_the_slope_finds_exaggeration() -> None:
    """True chances have a slope of one; doubled logits have a slope of one half."""
    # Many true chances.
    truth = np.random.default_rng(2).uniform(0.2, 0.8, 5000)
    # Logits twice as large as they should be.
    loud = truth**2 / (truth**2 + (1 - truth) ** 2)
    # The truth against itself.
    assert slope(truth, truth).value == pytest.approx(1.0, abs=1e-3)
    # The loud forecast against the truth.
    assert slope(loud, truth).value == pytest.approx(0.5, abs=1e-3)
