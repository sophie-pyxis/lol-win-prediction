"""Repeat the study and compare it with the committed numbers.

What it does: runs the main comparison again, and small versions of the slow experiments.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    study functions -> numbers -> docs/results.json (same values?) and the claims of the README
"""

# The committed results.
import json

# Paths are the type of the temporary folder.
from pathlib import Path

# Nested results have mixed types.
from typing import Any

# Arrays for the leak test.
import numpy as np

# pytest gives fixtures and the approximate comparison.
import pytest

# The study as a module, so its constants are close by.
from lol_win import study

# The raw tables of the main world go through the real checks.
from lol_win.matches import assemble

# Settings as the study chose them.
from lol_win.ratings import Settings

# The simulated game.
from lol_win.world import World, raw_tables


# Read once for all tests.
@pytest.fixture(scope="module")
def committed() -> Any:
    """Return the numbers that the documents quote."""
    # Written by the demo task.
    return json.loads((study.DOCS / "results.json").read_text(encoding="utf-8"))


# Processors round the last bit differently, and one bit can turn one simulated coin.
# One changed match of 9,000 moves an accuracy by 0.0001, so this leaves room for a few of them.
TOLERANCE = 5e-4


# Counts and names must be exact; only measured numbers get the tolerance.
def close(found: Any, expected: Any) -> bool:
    """Say whether two nested results are equal up to a very small difference."""
    # Dictionaries need the same names in both.
    if isinstance(expected, dict):
        # And close values.
        return found.keys() == expected.keys() and all(close(found[key], expected[key]) for key in expected)
    # Lists need the same length.
    if isinstance(expected, list):
        # And close items.
        return len(found) == len(expected) and all(close(a, b) for a, b in zip(found, expected, strict=True))
    # Measured numbers are the only values with a fraction.
    if isinstance(expected, float):
        # The same tolerance for every score.
        return bool(abs(found - expected) <= TOLERANCE)
    # Whole numbers and texts do not depend on the processor.
    return bool(found == expected)


# The promise "every number comes from a run that anyone can repeat".
def test_the_main_results_can_be_repeated(committed: Any) -> None:
    """The comparison of the models gives the committed numbers again."""
    # The same world as in the study.
    played, truth = World(study.SEED).play(study.PER_PATCH)
    # The same door, with the same damage.
    matches, dropped = assemble(raw_tables(played, study.DAMAGED))
    # Forty matches with four faults.
    assert dropped == committed["data"]["dropped"]
    # The comparison itself.
    found, _, _ = study.compare(matches, truth[study.DAMAGED :])
    # Every score, bin and setting.
    for key, value in study.tidy(found).items():
        # The name of the result shows up when this fails.
        assert close(value, committed[key]), key


# The ceiling does not depend on any model.
def test_the_ceilings_can_be_repeated(committed: Any) -> None:
    """The best possible accuracy for each spread is the committed one."""
    # This experiment is fast enough to run in full.
    assert close(study.tidy(study.ceilings()), committed["ceilings"])


# A choice that sees the test is a leak that no score can show.
def test_the_settings_are_chosen_without_the_test_patches() -> None:
    """Results after patch 6 have no influence on the chosen settings."""
    # A small season.
    matches, _ = World(9).play(100)
    # A few candidates are enough.
    options = [Settings(spread, 0.02) for spread in (0.02, 0.1, 0.5)]
    # The choice with the real future.
    before = study.choose(matches, options)
    # A future in which blue always wins.
    matches.won[matches.patch >= study.TEST[0]] = 1.0
    # The choice is the same.
    assert study.choose(matches, options) == before


# If the model is right about the game, its intervals must keep their promise.
def test_the_intervals_hold_the_truth_when_no_pair_effects_exist() -> None:
    """About 95% of the true strengths lie inside, for rare and for popular champions."""
    # Fewer worlds than in the study, to stay fast.
    found = study.recovery(Settings(0.2, 0.04), pairs=0.0, worlds=30)
    # Each group on its own, because a good average can hide a bad group.
    for group, estimate in found["coverage"].items():
        # Thirty worlds leave some luck, so the limit is a little lower.
        assert estimate.value > 0.92, group


# The limits of the README must be true as well.
def test_hidden_pair_effects_make_popular_intervals_too_short(committed: Any) -> None:
    """The documents may not claim 95% for the full simulated game."""
    # Popular champions, with pair effects that the model does not know.
    assert committed["recovery"]["coverage"]["popular"][2] < 0.95
    # The same group without them.
    assert committed["recovery_no_pairs"]["coverage"]["popular"][1] > 0.95


# The trap that the page is about.
def test_the_best_win_rate_of_an_early_table_is_mostly_a_rare_champion() -> None:
    """After one patch the naive table is won by luck more often than the careful one."""
    # A small version of the experiment.
    found = study.first_places(Settings(0.2, 0.04), patches=1, worlds=40)
    # Which rule falls for rare champions?
    assert found["is_rare"]["win_rate"].value > 2 * found["is_rare"]["low"].value


# A shuffled split lets the model see the future.
def test_a_shuffled_test_flatters_the_model(committed: Any) -> None:
    """The gain from shuffling is real: its interval is over zero."""
    # Lower end of the interval.
    assert committed["shuffled_gain"][1] > 0.0


# Without the repository around it, the package has no docs folder.
def test_the_study_runs_outside_the_repository(
    # Replaces the folder and the slow run.
    monkeypatch: pytest.MonkeyPatch,
    # An empty place on the disk.
    tmp_path: Path,
    # Catches the printed table.
    capsys: pytest.CaptureFixture[str],
    # Stands in for the results of a full run.
    committed: Any,
) -> None:
    """The table is printed, and no folder is created."""
    # A folder that does not exist, as after a normal install.
    monkeypatch.setattr(study, "DOCS", tmp_path / "docs")
    # The full run takes a minute and is not the subject here.
    monkeypatch.setattr(study, "run", lambda: (committed, {}))
    # This crashed when it tried to write the files.
    study.main()
    # The answer of the project is on the screen.
    assert "Best possible accuracy" in capsys.readouterr().out
    # Nothing was written.
    assert not (tmp_path / "docs").exists()


# A guard for the helper above, because a helper that always agrees proves nothing.
def test_the_comparison_helper_sees_a_difference() -> None:
    """A difference in the third digit or in a count is reported."""
    # Nested, as in the results.
    assert not close({"a": [0.501]}, {"a": [0.5]})
    # A count has no tolerance.
    assert not close({"n": 9001}, {"n": 9000})
    # And a missing name is found too.
    assert not close({}, {"a": 1.0})
    # Equal values pass.
    assert close({"a": [np.float64(0.5)]}, {"a": [0.5]})
