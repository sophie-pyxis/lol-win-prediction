"""Run the whole study and write the numbers that every document quotes.

What it does: simulates the raw tables, chooses settings in time order, tests, and checks the truth.
Who calls it: `python tasks.py up` and `demo`; the tests call `run()` directly.
What it returns: `run()` gives two dictionaries, written as docs/results.json and docs/weights.json.

    raw tables -> assemble -> patches 1-3 learn | 4-6 choose settings | 7-12 test -> results.json
                                                                          |
    many small worlds with a known truth -> coverage, ranking trap, ceiling, volume
                                                                          |
    beliefs after patch 1, 4 and 12 -------------------------------------> weights.json (simulator)
"""

# Results travel as JSON, which people, Python and the browser can all read.
import json

# Paths work the same on all systems.
from pathlib import Path

# The results contain nested values of several types.
from typing import Any

# Averages over matches and worlds.
import numpy as np

# Masks over matches are arrays of true and false.
from numpy.typing import NDArray

# The checks on the raw data.
from lol_win.matches import Floats, Matches, assemble

# The models of the comparison.
from lol_win.ratings import Belief, Settings, columns, elo, learn, side_only, start, walk

# Scores with intervals.
from lol_win.scoring import Estimate, brier, ceiling, hits, log_loss, mean, reliability, slope

# The simulated game and its truth.
from lol_win.world import CHAMPIONS, NAMES, PATCHES, World, raw_tables, sigmoid

# The seed of the first version, kept so that nobody can say it was picked for a nice result.
SEED = 5
# Matches on each patch in the main world.
PER_PATCH = 1500
# Damaged matches in the raw tables, to show that the checks work.
DAMAGED = 40
# Settings are chosen on patches 4 to 6 (counted from zero here).
CHOOSE = (3, 6)
# The scores come from patches 7 to 12, which no choice has seen.
TEST = (6, PATCHES)
# The first version used a fixed penalty of 1 and gave every past match the same weight.
FIRST_VERSION = Settings(spread=1.0, drift=0.0)
# Matches on each patch in the small worlds.
SMALL = 500
# The size of the true pair effects in the simulated game.
TRUE_PAIRS = 0.04
# Worlds in the recovery experiment; each has 30 champions with a known strength.
WORLDS = 200
# The documents live beside the page.
DOCS = Path(__file__).resolve().parents[2] / "docs"


# Settings, scores and figures all need a window of time.
def _window(matches: Matches, window: tuple[int, int]) -> NDArray[np.bool_]:
    """Return a mask for the matches from the first patch up to, but not including, the last."""
    # Both ends in one expression.
    return np.asarray((matches.patch >= window[0]) & (matches.patch < window[1]))


# A setting is a choice, and a choice may not look at the test.
def choose(matches: Matches, options: list[Settings]) -> Settings:
    """Return the settings with the lowest log loss on the choosing patches."""
    # Later patches are cut away first, so using them is impossible.
    past = matches.select(matches.patch < CHOOSE[1])
    # The window that decides.
    window = _window(past, CHOOSE)

    # The score of one candidate.
    def score(option: Settings) -> float:
        """Return the average log loss of one candidate on the choosing patches."""
        # Walk forward and keep only the decisive patches.
        return float(log_loss(walk(past, option)[0][window], past.won[window]).mean())

    # The smallest loss wins; the first one wins a tie.
    return min(options, key=score)


# Settings of the simple model that are worth trying.
SIMPLE = [Settings(spread, drift) for spread in (0.05, 0.1, 0.2, 0.4) for drift in (0.0, 0.02, 0.04, 0.08)]


# The pair model keeps the simple settings and adds one more.
def with_pairs(base: Settings) -> list[Settings]:
    """Return the candidates for the model with pair effects."""
    # From nearly no pair effects to large ones.
    return [Settings(base.spread, base.drift, pairs) for pairs in (0.01, 0.03, 0.09)]


# Five digits are more than the intervals deserve, and hide most differences between processors.
def tidy(value: Any) -> Any:
    """Round every number inside a nested result."""
    # Estimates and bins are tuples; JSON knows only lists.
    if isinstance(value, (list, tuple)):
        # The same rule for each part.
        return [tidy(item) for item in value]
    # Dictionaries keep their names.
    if isinstance(value, dict):
        # Only the values are rounded.
        return {key: tidy(item) for key, item in value.items()}
    # Whole numbers and texts stay as they are; adding zero turns -0.0 into 0.0.
    return round(float(value), 5) + 0.0 if isinstance(value, (float, np.floating)) else value


# The comparison of all models on the same unseen matches.
def compare(matches: Matches, truth: Floats) -> tuple[dict[str, Any], Settings, list[Belief]]:
    """Return the scores, the chosen settings and the beliefs of the adopted model."""
    # The simple model is chosen first.
    simple = choose(matches, SIMPLE)
    # The pair model starts from it.
    paired = choose(matches, with_pairs(simple))
    # The past, for the choice of the Elo gain.
    early = _window(matches, CHOOSE)
    # Elo chances for a wide range of gains.
    gains = {gain: elo(matches, gain) for gain in (0.0006, 0.00125, 0.0025, 0.005, 0.01, 0.02)}
    # The same rule: the lowest log loss on the choosing patches.
    gain = min(gains, key=lambda item: float(log_loss(gains[item][early], matches.won[early]).mean()))
    # The adopted model, with the beliefs that the page shows.
    adopted, beliefs = walk(matches, simple)
    # All rivals in the order of the table.
    chances = {
        # Knows only which side wins more often.
        "side": side_only(matches),
        # One number for each champion, updated match by match.
        "elo": gains[gain],
        # The settings of the first version, now tested in time order.
        "first": walk(matches, FIRST_VERSION)[0],
        # Strength with doubt and drift.
        "adopted": adopted,
        # The same plus 870 pair effects.
        "pairs": walk(matches, paired)[0],
        # The true chances: nobody can do better on average.
        "truth": truth,
    }
    # Only the patches that no choice has seen.
    test = _window(matches, TEST)
    # Results of the test patches.
    won = matches.won[test]
    # The reference for the paired differences.
    base = log_loss(adopted[test], won)
    # One entry for each model.
    scores = {
        # Every score is an average with an interval.
        name: {
            # The score that decides.
            "log_loss": mean(log_loss(chance[test], won)),
            # The squared distance.
            "brier": mean(brier(chance[test], won)),
            # The share of right favourites.
            "accuracy": mean(hits(chance[test], won)),
            # Same matches, so most of the luck cancels out; negative means better than adopted.
            "against_adopted": mean(log_loss(chance[test], won) - base),
        }
        # The order of the dictionary is the order of the table.
        for name, chance in chances.items()
    }
    # What the page and the documents need.
    found = {
        # How many matches decide.
        "test_matches": len(won),
        # The scores of all models.
        "scores": scores,
        # The chosen settings, for the reader who wants to repeat the run.
        "settings": {"spread": simple.spread, "drift": simple.drift, "pairs": paired.pairs, "elo_gain": gain},
        # Promise against reality in ten groups.
        "reliability": reliability(adopted[test], won),
        # The same curve as one number, beside the slope of the true chances.
        "slope": {"adopted": slope(adopted[test], won), "truth": slope(truth[test], won)},
        # Knowing every true chance gives this accuracy on average.
        "ceiling_accuracy": ceiling(truth[test]),
        # Share of the variance of the result that the draft holds.
        "draft_share": float(truth[test].var() / (won.mean() * (1.0 - won.mean()))),
    }
    # The beliefs feed the ranking and the simulator.
    return found, simple, beliefs


# How much a shuffled test would have flattered the model.
def shuffled_gain(matches: Matches, settings: Settings) -> Estimate:
    """Return the log loss in time order minus the log loss of a shuffled test, on the same matches."""
    # Four random groups; the seed makes the split repeatable.
    group = np.random.default_rng(SEED).integers(0, 4, len(matches.won))
    # The simple table of effects.
    table = columns(matches.blue, matches.red)
    # Filled group by group.
    chance = np.zeros(len(matches.won))
    # Each group is predicted by a model that saw the other three.
    for number in range(4):
        # The group that is hidden this time.
        hidden = group == number
        # Matches of the future are among the visible ones, and this is the fault.
        belief = learn(start(settings), table[~hidden], matches.won[~hidden])
        # A forecast that already knows the later patches.
        chance[hidden] = sigmoid(table[hidden] @ belief.mean)
    # The honest chances for the same model.
    honest = walk(matches, settings)[0]
    # Both are judged on the test patches only.
    test = _window(matches, TEST)
    # A positive value is the flattery of the shuffled test.
    return mean((log_loss(honest, matches.won) - log_loss(chance, matches.won))[test])


# One line for each champion, with everything that the ranking needs.
def ranking(matches: Matches, belief: Belief, strength: Floats) -> list[dict[str, Any]]:
    """Return games, raw win rate, estimate, interval and truth of each champion."""
    # Strengths measured from the average champion.
    shown = belief.centred()
    # Half widths of the intervals.
    margins = shown.margin()
    # The truth is measured in the same way.
    truth = strength - strength.mean()
    # Collected in the order of the names.
    rows: list[dict[str, Any]] = []
    # One champion at a time.
    for number, name in enumerate(NAMES):
        # Matches with this champion on the blue side.
        blue = (matches.blue == number).any(axis=1)
        # And on the red side.
        red = (matches.red == number).any(axis=1)
        # Games decide how much we can know.
        games = int(blue.sum() + red.sum())
        # Wins on either side.
        wins = float(matches.won[blue].sum() + (1.0 - matches.won[red]).sum())
        # Position 0 of the belief is the side advantage.
        centre, margin = float(shown.mean[1 + number]), float(margins[1 + number])
        # The numbers that the figure and the simulator show.
        rows.append(
            # One flat record for each champion.
            {
                # The label of the champion.
                "name": name,
                # The size of the evidence.
                "games": games,
                # What a naive table would sort by; a champion that never played gets one half.
                "win_rate": wins / games if games else 0.5,
                # The estimate with its interval.
                "strength": Estimate(centre, centre - margin, centre + margin),
                # Known only because the game is simulated.
                "truth": float(truth[number]),
            }
        )
    # The caller sorts as it needs.
    return rows


# Known-truth recovery: are the intervals as good as they claim?
def recovery(settings: Settings, pairs: float, worlds: int = WORLDS) -> dict[str, Any]:
    """Repeat a season in many worlds with known strengths and check intervals and calibration."""
    # Was the truth inside the interval? Rows are worlds and columns run from rare to popular.
    inside = np.zeros((worlds, CHAMPIONS))
    # Games of each champion, in the same order.
    games = np.zeros((worlds, CHAMPIONS))
    # The same question for the side advantage.
    side = np.zeros(worlds)
    # The calibration slope of each world.
    slopes = np.zeros(worlds)
    # Each world is a new game with a new truth.
    for number in range(worlds):
        # Seeds far from the main world, so no world is used twice.
        world = World(1000 + number, pairs=pairs)
        # A smaller season, as for a new game or a small league.
        matches, known = world.play(SMALL)
        # Forecasts, and the belief at the end of the season.
        chance, beliefs = walk(matches, settings)
        # Everything about each champion, against the strength on the last patch.
        rows = ranking(matches, beliefs[-1], world.strength[-1])
        # Rare champions first.
        rows.sort(key=lambda row: int(row["games"]))
        # One check for each champion.
        inside[number] = [row["strength"].low <= row["truth"] <= row["strength"].high for row in rows]
        # Keep the evidence for the averages.
        games[number] = [row["games"] for row in rows]
        # The side advantage is the first effect.
        side[number] = abs(beliefs[-1].mean[0] - world.side) <= beliefs[-1].margin()[0]
        # Only later patches, as in the main test.
        test = _window(matches, TEST)
        # True chances in place of results take the luck of the coin away.
        slopes[number] = slope(chance[test], known[test]).value
    # Three groups of ten champions.
    groups = {"rare": slice(0, 10), "middle": slice(10, 20), "popular": slice(20, 30)}
    # Shares and averages over all worlds.
    return {
        # Coverage by group; the mean of each world is one independent value.
        "coverage": {name: mean(inside[:, part].mean(axis=1)) for name, part in groups.items()},
        # Coverage of the side advantage.
        "coverage_side": mean(side),
        # The typical evidence in each group.
        "games": {name: float(np.median(games[:, part])) for name, part in groups.items()},
        # On average, does the model exaggerate?
        "slope": mean(slopes),
    }


# The trap of every tier list: the top of a table is full of luck.
def first_places(settings: Settings, patches: int, worlds: int = WORLDS) -> dict[str, Any]:
    """Ask three rules for the best champion after some patches, and look up its true place."""
    # Was the winner of each rule truly among the best five?
    good: dict[str, list[float]] = {"win_rate": [], "strength": [], "low": []}
    # Was the winner of each rule one of the ten rarest champions?
    rare: dict[str, list[float]] = {"win_rate": [], "strength": [], "low": []}
    # The same worlds as in the recovery experiment.
    for number in range(worlds):
        # A new game with a new truth.
        world = World(1000 + number)
        # Its small season.
        matches, _ = world.play(SMALL)
        # What is known after the first patches.
        belief = walk(matches, settings)[1][patches - 1]
        # The table that a fan site would publish at that moment.
        rows = ranking(matches.select(matches.patch < patches), belief, world.strength[patches - 1])
        # A champion that nobody has played cannot be in a table.
        rows = [row for row in rows if row["games"]]
        # Truly strongest first.
        best = [row["name"] for row in sorted(rows, key=lambda row: -float(row["truth"]))][:5]
        # The ten with the fewest games.
        few = [row["name"] for row in sorted(rows, key=lambda row: int(row["games"]))][:10]
        # Three ways to read the same table.
        keys = {
            # The naive rule: the highest win rate.
            "win_rate": [float(row["win_rate"]) for row in rows],
            # The estimate that is pulled to the average.
            "strength": [float(row["strength"].value) for row in rows],
            # The careful rule: the best lower end.
            "low": [float(row["strength"].low) for row in rows],
        }
        # The champion that each rule puts first.
        for rule, values in keys.items():
            # The name at the position of the highest value.
            winner = rows[int(np.argmax(values))]["name"]
            # One answer for each world.
            good[rule].append(float(winner in best))
            # The second answer shows where the errors come from.
            rare[rule].append(float(winner in few))
    # Shares with intervals over worlds.
    return {
        # How far into the season.
        "patches": patches,
        # How often each rule finds a champion of the true top five.
        "in_top5": {rule: mean(np.array(found)) for rule, found in good.items()},
        # How often each rule puts a rare champion first.
        "is_rare": {rule: mean(np.array(found)) for rule, found in rare.items()},
    }


# The question of the project: how much can a draft explain at all?
def ceilings() -> list[dict[str, float]]:
    """Return the best possible accuracy for games with small and large champion differences."""
    # One entry for each spread.
    rows = []
    # From an almost balanced game to the invented world of the first version (0.45).
    for spread in (0.03, 0.06, 0.09, 0.12, 0.2, 0.3, 0.45):
        # Several worlds, because one draw of 30 champions can be unusual; only the champions act.
        worlds = [World(3000 + number, spread, drift=0.0, pairs=0.0) for number in range(20)]
        # The true chances of many drafts in each world.
        chances = [world.play(200)[1] for world in worlds]
        # The spread and what it allows.
        rows.append(
            # Two views on the same spread, and the answer.
            {
                # Standard deviation on the logit scale.
                "spread": spread,
                # Win rate, among average champions, of one that is one standard deviation better.
                "typical_win_rate": float(1.0 / (1.0 + np.exp(-spread))),
                # Nobody who sees only the draft can beat this on average.
                "accuracy": float(np.mean([ceiling(chance) for chance in chances])),
            }
        )
    # Sorted by spread, as written above.
    return rows


# When is the richer model worth its 870 extra effects?
def volume(settings: Settings, worlds: int = 4) -> list[dict[str, Any]]:
    """Return the gain of the pair model for several volumes, with and without true pair effects."""
    # One entry for each volume and kind of world.
    rows: list[dict[str, Any]] = []
    # The size of the true pair effects: as in the main world, or none.
    for truth in (TRUE_PAIRS, 0.0):
        # From a small league to a busy one; larger volumes would take minutes, not seconds.
        for per_patch in (100, 300, 1000):
            # The gain in each world.
            gains = []
            # The same seeds for each volume, so the lines can be compared.
            for number in range(worlds):
                # A new game.
                world = World(5000 + number, pairs=truth)
                # Its season, with the true chances.
                matches, chance = world.play(per_patch)
                # The size of the pair effects is chosen without looking at the test.
                paired = choose(matches, with_pairs(settings))
                # Judge both on the test patches.
                test = _window(matches, TEST)
                # Chances of the two models.
                simple, rich = walk(matches, settings)[0][test], walk(matches, paired)[0][test]
                # With the truth at hand, the expected loss needs no coin, which removes most noise.
                known = chance[test]
                # Expected log loss of the simple model minus that of the rich one.
                gain = known * np.log(rich / simple) + (1.0 - known) * np.log((1.0 - rich) / (1.0 - simple))
                # One number for each world.
                gains.append(float(gain.mean()))
            # Four worlds are too few for an interval, so the lowest and the highest gain are reported.
            spread = Estimate(float(np.mean(gains)), min(gains), max(gains))
            # One point of the chart.
            rows.append({"true_pairs": truth, "per_patch": per_patch, "gain": spread})
    # Ready for two lines in one chart.
    return rows


# Everything that the browser needs to repeat the prediction.
def weights(matches: Matches, beliefs: list[Belief], world: World) -> dict[str, Any]:
    """Return beliefs at three moments, naive win rates and the truth, with short numbers."""
    # One entry for each moment.
    moments = []
    # Early, middle and end of the season.
    for patch in (0, 3, PATCHES - 1):
        # What was known then, measured from the average champion.
        belief = beliefs[patch].centred()
        # The history that was available then.
        past = matches.select(matches.patch <= patch)
        # The truth of the same moment, because champions change later.
        real = world.strength[patch]
        # Games and win rates of that history.
        rows = ranking(past, beliefs[patch], real)
        # Short numbers keep the page light; the tests measure what the rounding costs.
        moments.append(
            # One moment of the season.
            {
                # Counted from one, as people do.
                "patches": patch + 1,
                # The size of the history.
                "matches": len(past.won),
                # Side advantage first, then the champions.
                "mean": [round(value, 6) for value in belief.mean.tolist()],
                # The full covariance, because errors of champions are linked.
                "covariance": [[round(value, 8) for value in row] for row in belief.covariance.tolist()],
                # Evidence for each champion.
                "games": [row["games"] for row in rows],
                # The naive ranking.
                "win_rate": [round(row["win_rate"], 4) for row in rows],
                # Lets the simulator show who was right; the model never reads it.
                "truth": np.round(real - real.mean(), 5).tolist(),
            }
        )
    # The part of the truth that never changes during the season.
    truth = {
        # The side advantage of the simulated game.
        "side": world.side,
        # True effects of team mates.
        "synergy": np.round(world.synergy, 4).tolist(),
        # True effects of rivals.
        "counter": np.round(world.counter, 4).tolist(),
    }
    # Names, moments and truth in one file.
    return {"names": list(NAMES), "moments": moments, "truth": truth}


# A small helper, because the side advantage has the same form as every other result.
def _side(belief: Belief) -> Estimate:
    """Return the side advantage with its interval."""
    # The first effect and its half width.
    centre, margin = float(belief.mean[0]), float(belief.margin()[0])
    # Value, lower end and upper end.
    return Estimate(centre, centre - margin, centre + margin)


# The study from start to end.
def run(worlds: int = WORLDS) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return the results and the weights; the same input always gives the same output."""
    # The main world.
    world = World(SEED)
    # A season with its true chances.
    played, truth = world.play(PER_PATCH)
    # The raw tables, a few of them damaged on purpose, go through the same door as real data would.
    matches, dropped = assemble(raw_tables(played, DAMAGED))
    # The damaged matches are the first ones, so the truth of the others lines up again.
    truth = truth[DAMAGED:]
    # The comparison of the models.
    found, settings, beliefs = compare(matches, truth)
    # All results under short names.
    results = {
        # What went in and what was refused.
        "data": {"raw_matches": len(played.won), "clean_matches": len(matches.won), "dropped": dropped},
        # Scores of all models.
        **found,
        # Flattery of a shuffled test.
        "shuffled_gain": shuffled_gain(matches, FIRST_VERSION),
        # The side advantage with its interval, beside the truth.
        "side": {"estimate": _side(beliefs[-1]), "truth": world.side},
        # One line for each champion.
        "ranking": ranking(matches, beliefs[-1], world.strength[-1]),
        # How many repeats are behind the next three results.
        "worlds": worlds,
        # Intervals and calibration when pair effects exist and the model does not know them.
        "recovery": recovery(settings, TRUE_PAIRS, worlds),
        # The same without pair effects, when the model is right about the game.
        "recovery_no_pairs": recovery(settings, 0.0, worlds),
        # The ranking trap at the start and at the end of a season.
        "first_places": [first_places(settings, patches, worlds) for patches in (1, PATCHES)],
        # The best possible accuracy.
        "ceilings": ceilings(),
        # The value of pair effects by volume.
        "volume": volume(settings),
    }
    # Rounded once, here, so every document shows the same digits.
    return tidy(results), weights(matches, beliefs, world)


# The command line version.
def main() -> None:
    """Run the study, write both files and print the findings."""
    # A sign of life, because the run takes some seconds.
    print("Simulating seasons and testing six forecasts in time order...", flush=True)
    # All the work.
    results, exported = run()
    # Installed as a package there is no docs folder, and the table below is still useful.
    if DOCS.is_dir():
        # The numbers behind every sentence of the documents.
        (DOCS / "results.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8", newline="\n")
        # Compact, because no person reads the weights.
        compact = json.dumps(exported, separators=(",", ":")) + "\n"
        # The page and the test of the page read this file.
        (DOCS / "weights.json").write_text(compact, encoding="utf-8", newline="\n")
    # A short table for the terminal.
    print(f"{'forecast':<10}{'log loss':>10}{'accuracy':>10}   difference to adopted (95% interval)")
    # One line for each model.
    for name, score in results["scores"].items():
        # The three parts of the difference; minus is better than the adopted model.
        gap, low, high = score["against_adopted"]
        # The two averages that readers compare.
        loss, right = score["log_loss"][0], score["accuracy"][0]
        # Signs show the direction of the difference.
        print(f"{name:<10}{loss:>10.4f}{right:>10.1%}   {gap:+.4f} [{low:+.4f}, {high:+.4f}]")
    # The answer to the question of the project.
    print(f"Best possible accuracy from the draft alone: {results['ceiling_accuracy']:.1%}")
