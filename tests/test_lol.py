import numpy as np
import pytest

from lol_win.data import match_table, synthetic
from lol_win.model import evaluate


@pytest.fixture(scope="module")
def tables():
    return synthetic()


@pytest.fixture(scope="module")
def result(tables):
    participants, stats, _ = tables
    return evaluate(*match_table(participants, stats))


def test_one_row_per_match_with_five_picks_a_side(tables):
    participants, stats, _ = tables
    features, target = match_table(participants, stats)
    assert len(features) == participants["matchid"].nunique() == len(target)
    assert ((features == 1).sum(axis=1) == 5).all() and ((features == -1).sum(axis=1) == 5).all()


def test_the_join_uses_the_participant(tables):
    participants, stats, _ = tables
    _, target = match_table(participants, stats)
    blue = participants[participants["player"] == 1].set_index("id")["matchid"]
    expected = stats.set_index("id")["win"].reindex(blue.index)
    assert (target.reindex(blue).to_numpy() == expected.to_numpy()).all()


def test_incomplete_matches_are_dropped(tables):
    participants, stats, _ = tables
    features, _ = match_table(participants.iloc[1:], stats)
    assert 0 not in features.index and 1 in features.index


def test_the_model_learns_champion_strength(tables, result):
    model, scores = result
    assert scores["auc"] > 0.7 and scores["accuracy"] > scores["accuracy of the most common side"]
    assert np.corrcoef(model.model.coef_[0], tables[2][list(model.champions)])[0, 1] > 0.9


def test_swapping_the_sides_swaps_the_chance(result):
    model, _ = result
    one, two = [0, 1, 2, 3, 4], [5, 6, 7, 8, 9]
    assert model.blue_win(one, two) + model.blue_win(two, one) == pytest.approx(1, abs=0.05)


@pytest.mark.parametrize("blue", [[0, 1, 2, 3], [0, 1, 2, 3, 5], [0, 1, 2, 3, 999]])
def test_impossible_line_ups_are_refused(result, blue):
    with pytest.raises(ValueError):
        result[0].blue_win(blue, [5, 6, 7, 8, 9])
