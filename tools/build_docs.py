"""Draw every figure and write the page, from the committed results.

What it does: turns docs/results.json and docs/weights.json into figures and page.
Who calls it: `python tasks.py docs` and `up`; tests/test_page.py calls build() and compares.
What it returns: `build()` gives a dictionary of path and text; `main()` writes both languages.

    results.json --+--> one function per figure --> check --> docs/img/*.svg --+
                   |                                                           +--> docs/index.html, docs/pt/index.html
    weights.json --+--> simulator.html (weights inside) + simulator.js --------+
"""

# Results and weights are stored as JSON.
import json

# sys gives the exit code that stops the CI.
import sys

# Paths work the same on all systems.
from pathlib import Path

# The results contain nested values of several types.
from typing import Any

# The engine that refuses unreadable figures.
from figures import INK, INK_SOFT, KINDS, Figure, sequence

# The template of the page.
from page import Page, render

# The opening scene has its own file, because it is long.
from scene import scene

# The language of figures and page, and sentences with numbers.
from words import LANGUAGES, figures_folder, join, language, missing, page_file, tell

# The documents folder is beside tools/.
DOCS = Path(__file__).resolve().parents[1] / "docs"
# Address of the code, for links that must work from the published page.
REPO = "https://github.com/sophie-pyxis/lol-win-prediction"


# Chances are easier to read as percentages.
def percent(value: float, digits: int = 1) -> str:
    """Write a share as a percentage."""
    # One digit is enough for the intervals of this study.
    return f"{100 * value:.{digits}f}%"


# Estimates appear in figures, tables and cards in the same form.
def ends(estimate: list[float], digits: int = 1) -> str:
    """Write an estimate as a percentage with its interval."""
    # The value first, because many readers stop there.
    return f"{percent(estimate[0], digits)} ({percent(estimate[1], digits)} to {percent(estimate[2], digits)})"


# Differences in log loss are small, so they get four digits and a sign.
def gap(estimate: list[float]) -> str:
    """Write a difference with its interval."""
    # A real minus sign has the same width as the plus sign.
    return f"{estimate[0]:+.4f} ({estimate[1]:+.4f} to {estimate[2]:+.4f})".replace("-", "−")


# Points with intervals appear in four figures.
def whisker(figure: Figure, places: tuple[float, float, float], y: float, kind: str) -> None:
    """Draw a point with its interval; places are the x positions of value, low and high."""
    # Unpack the three positions.
    value, low, high = places
    # Colour by meaning, as in all figures.
    colour = KINDS[kind]
    # The interval is a line with two end marks.
    figure.raw(
        # One path for the line and its ends.
        f'<path d="M{low:.1f} {y:.1f}H{high:.1f}M{low:.1f} {y - 5:.1f}v10M{high:.1f} {y - 5:.1f}v10" '
        # Slightly pale, so the point stays in front.
        f'stroke="{colour}" stroke-width="2.2" stroke-opacity=".75"/>'
    )
    # The point breathes slowly but never moves.
    figure.raw(f'<circle class="breathe" cx="{value:.1f}" cy="{y:.1f}" r="5" fill="{colour}"/>')


# Upright or flat reference lines give the eye a zero.
def rule(figure: Figure, x1: float, y1: float, x2: float, y2: float, kind: str) -> None:
    """Draw a dashed reference line behind the data."""
    # Behind everything, because it is only a reference.
    figure.raw(
        # From the first point to the second.
        f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{KINDS[kind]}" '
        # Dashes say "reference, not data".
        'stroke-width="1.6" stroke-dasharray="6 5" stroke-opacity=".8"/>',
        # The data lies over it.
        behind=True,
    )


# The scene of the README and of the page.
def hero(results: dict[str, Any]) -> Figure:
    """Draw the opening scene with the finding as its title."""
    # A whole percentage is enough for a title.
    best = percent(results["ceiling_accuracy"], 0)
    # The finding with its number.
    title = tell("Even a perfect reader of drafts names the winner in only {best} of matches", best=best)
    # What the picture shows, for people who do not see it.
    alt = "Two mirrored constellations of five abstract sigils face each other over a glowing river, joined by threads."
    # The key explains the picture in one line.
    how = "Ten picks, two banks, one river. Threads are the meetings between rivals; dotted lines join team mates."
    # The canvas of the scene.
    figure = Figure("hero", title, "Opening scene", how, alt, 470)
    # The drawing itself.
    figure.raw(scene(760, 470, 30))
    # Ready to be checked and written.
    return figure


# Figure 1: the question of the project, for any game.
def ceiling_chart(results: dict[str, Any]) -> Figure:
    """Draw the best possible accuracy against the spread of champion strengths."""
    # One point for each spread.
    rows = results["ceilings"]
    # The spread of this version and the one that the first version invented.
    ours = next(row for row in rows if row["spread"] == 0.12)
    # The last point is the first version.
    old = rows[-1]
    # The finding compares the two worlds.
    title = tell(
        # The number at the end is measured, and the first one is quoted from version 1.
        "The first version scored 70% because champions as uneven as its own allow {best}",
        # A whole percentage is enough for a title.
        best=percent(old["accuracy"], 0),
    )
    # How to read the axes.
    how = "The line is the accuracy of someone who knows every true chance. No model can beat it on average."
    # All values in words.
    alt = join([tell("spread {x} gives {y}", x=str(row["spread"]), y=percent(row["accuracy"])) for row in rows])
    # A tall canvas for one line.
    figure = Figure("ceiling", title, "Chart of real results", how, alt, 380)
    # The plot area.
    x, y, w, h = 80.0, 50.0, 640.0, 260.0
    # Marks across: the spread, and what it means for a champion.
    ticks = [(row["spread"] / 0.5, f"{row['spread']}") for row in rows if row["spread"] in (0.03, 0.12, 0.2, 0.3, 0.45)]
    # Marks upwards, from a coin to 75%.
    levels = [(index / 5, f"{50 + 5 * index}%") for index in range(6)]
    # Axes with their names.
    figure.axes(x, y, w, h, ticks, levels, "Spread of champion strength (logit scale)", "Best possible accuracy")
    # The line of the ceiling.
    figure.line(x, y, w, h, [(row["spread"], row["accuracy"]) for row in rows], "gold", (0, 0.5), (0.5, 0.75))
    # Two worlds get a mark and words.
    for row, words, kind in ((ours, "this version", "core"), (old, "first version", "risk")):
        # Position on the canvas.
        px, py = x + w * row["spread"] / 0.5, y + h - h * (row["accuracy"] - 0.5) / 0.25
        # A large dot makes the two worlds easy to find on the line.
        figure.raw(f'<circle class="breathe" cx="{px:.1f}" cy="{py:.1f}" r="8" fill="{KINDS[kind]}"/>')
        # The words stay on the free side of the line.
        anchor, shift = ("start", 14) if kind == "core" else ("end", -14)
        # The name and the value.
        text = tell("{name}: {value}", name=words, value=percent(row["accuracy"]))
        # Below the line for ours and above it for the old one.
        figure.text(px + shift, py + (24 if kind == "core" else -8), text, 14, KINDS[kind], True, anchor)
    # What the spread of this version means for a player.
    typical = percent(ours["typical_win_rate"], 0)
    # One sentence turns the scale into something a player knows.
    words = tell("At 0.12 a champion one step over the average wins {share} of its matches.", share=typical)
    # Placed in the empty corner.
    figure.text(x + w, y + h - 14, words, 13, INK_SOFT, anchor="end")
    # Ready to be checked and written.
    return figure


# Figure 2: what was wrong with the test and what replaced it.
def before_after(results: dict[str, Any]) -> Figure:
    """Draw the shuffled test beside the test in time order."""
    # The measured flattery.
    flattery = results["shuffled_gain"][0]
    # The finding with its number.
    title = tell(
        # The reason is part of the title, because the number alone says little.
        "A shuffled test hides {loss} of log loss, because the model has already seen the future",
        # Four digits, as in the tables.
        loss=f"{flattery:.4f}",
    )
    # How to read the two rows.
    how = "Each square is a patch in time order. Violet: used to learn. Lime: used to choose. Gold: used to test."
    # Both parts in words.
    alt = "Before: every patch is part learning and part test. After: patches 1-3 learn, 4-6 choose, 7-12 test."
    # Two rows of twelve squares.
    figure = Figure("time-order", title, "Before and after", how, alt, 300)
    # Two frames, one for each version.
    figure.frame(10, 0, 740, 130, "Before: matches shuffled, 25% kept for the test", "risk")
    # The frame of the new version.
    figure.frame(10, 150, 740, 130, "After: every forecast comes before the results of its patch", "core")
    # Twelve patches in each row.
    for index in range(12):
        # Left edge of the square.
        left = 30 + index * 59
        # A wave that runs from left to right shows the direction of time.
        style = f'class="wave" style="animation-delay:{index * 0.3:.1f}s"'
        # Before: a quarter of every patch was in the test.
        for part in range(4):
            # The last quarter is the test.
            kind = "gold" if part == 3 else "app"
            # Four strips in one square.
            figure.raw(
                # Strips from top to bottom.
                f'<rect {style} x="{left}" y="{44 + part * 15}" width="50" height="13" rx="3" '
                # Colour tells what the strip is used for.
                f'fill="{KINDS[kind]}" fill-opacity=".8"/>'
            )
        # After: a patch has one use, except that the past keeps teaching.
        kind = "app" if index < 3 else "control" if index < 6 else "gold"
        # One square for each patch.
        figure.raw(
            # Same place as in the row above.
            f'<rect {style} x="{left}" y="194" width="50" height="58" rx="6" fill="{KINDS[kind]}" fill-opacity=".8"/>'
        )
        # The number of the patch, dark on the bright square.
        figure.text(left + 25, 229, str(index + 1), 15, "#0b0a09", True, "middle", False)
    # What happens after each patch in the new version.
    words = "After each patch is scored, its results join the past and the next patch is forecast."
    # Under the squares of the new version.
    figure.text(30, 271, words, 13, INK_SOFT)
    # Ready to be checked and written.
    return figure


# Figure 3: the parts of the program.
def containers() -> Figure:
    """Draw the modules and files with their calls."""
    # The finding is the direction of the arrows.
    title = "The truth of the simulated game goes only to the judge, never to a model"
    # How to read the shapes.
    how = "Boxes are Python modules or files. Arrows show what is handed over. Red: the hidden truth."
    # The whole picture in words.
    alt = "World hands raw tables to matches, then ratings, and true chances only to scoring; files feed the page."
    # Vertical, as a page is read.
    figure = Figure("containers", title, "Containers (C4)", how, alt, 560)
    # Everything runs in one place.
    figure.frame(10, 0, 740, 440, "Your computer: one Python process, no network", "external")
    # The simulated game on top.
    figure.box("world", 270, 40, 220, 66, "source", "world.py", "30 champions, 12 patches", icon="globe")
    # The checks stand between raw data and the model.
    figure.box("matches", 60, 160, 220, 66, "control", "matches.py", "typed keys, four checks", icon="shield")
    # The model at the centre.
    figure.box("ratings", 60, 280, 220, 66, "core", "ratings.py", "belief after each patch", icon="graph", focus=True)
    # The judge is the only one that may see the truth.
    figure.box("scoring", 480, 280, 220, 66, "app", "scoring.py", "losses with intervals", icon="chart")
    # Two files leave the process.
    figure.box("results", 480, 370, 220, 60, "data", "results.json", "every number quoted", icon="file")
    # The weights for the browser.
    figure.box("weights", 60, 370, 220, 60, "data", "weights.json", "three moments", icon="file")
    # The page is made from both.
    figure.box("page", 270, 480, 220, 66, "gold", "index.html", "figures and simulator", icon="window")
    # Raw rows go through the checks.
    figure.arrow("world", "matches", "raw tables", out="left", into="top")
    # The truth goes round the models.
    figure.arrow("world", "scoring", "true chances", out="right", into="top", kind="risk")
    # Only clean matches are learned.
    figure.arrow("matches", "ratings", "clean matches")
    # Forecasts are judged.
    figure.arrow("ratings", "scoring", "forecasts", out="right", into="left")
    # Results are stored.
    figure.arrow("scoring", "results")
    # Beliefs are stored for the simulator.
    figure.arrow("ratings", "weights")
    # The page reads the results.
    figure.arrow("results", "page", out="bottom", into="right")
    # And the weights.
    figure.arrow("weights", "page", out="bottom", into="left")
    # Ready to be checked and written.
    return figure


# Figure 4: who knows what, and when.
def forecast_sequence() -> Figure:
    """Draw one patch as a conversation."""
    # The finding is the order.
    title = "The forecast of a patch is written down before any of its results is read"
    # How to read the lines.
    how = "Read from top to bottom. Solid lines are calls, dashed lines are answers."
    # The conversation in words.
    alt = "For each patch the study sends drafts, gets chances, then sends results; the model learns and adds drift."
    # Three actors and seven rows.
    figure = Figure("sequence", title, "Sequence", how, alt, 420)
    # The engine places columns and rows.
    sequence(
        # The figure that receives the drawing.
        figure,
        # Who takes part.
        [("study", "Study", "app"), ("model", "Strength model", "core"), ("judge", "Scoring", "control")],
        # What is said, in time order.
        [
            # The question without the answer.
            ("study", "model", "drafts of patch t", "call"),
            # The forecast is fixed before any result is known.
            ("model", "study", "chance for each match", "reply"),
            # From here on the forecast cannot change.
            ("study", "judge", "chances and results", "call"),
            # The score of the patch.
            ("judge", "study", "loss with its interval", "reply"),
            # Only now does the model see results.
            ("study", "model", "results of patch t", "call"),
            # The learning step.
            ("model", "model", "update the belief", ""),
            # The game changes before the next patch.
            ("model", "model", "add doubt for patch t+1", ""),
        ],
    )
    # Ready to be checked and written.
    return figure


# Figure 5: the life of what we believe about one champion.
def belief_states() -> Figure:
    """Draw the states of the belief about a champion."""
    # The finding is the loop.
    title = "A belief gets sharper with each match and a little weaker with each patch"
    # How to read the boxes.
    how = "Boxes are states of what the model believes about one champion. Arrows are events."
    # The states in words.
    alt = "Unseen, then uncertain, then sharp; a new patch makes a sharp belief uncertain again; a long absence too."
    # Three states down the page, and a loop on the right.
    figure = Figure("states", title, "State", how, alt, 400)
    # Before the first match.
    figure.box("unseen", 60, 10, 300, 80, "external", "Unseen", "average strength, widest interval", icon="person")
    # After a few matches.
    figure.box("uncertain", 60, 155, 300, 80, "source", "Uncertain", "pulled to the average", icon="warning")
    # After many matches.
    figure.box("sharp", 60, 300, 300, 80, "core", "Sharp", "short interval, own estimate", icon="tick", focus=True)
    # The bell curves on the right show the same in shapes.
    for level, (wide, high, kind) in enumerate(((130, 26, "external"), (75, 44, "source"), (34, 62, "core"))):
        # The base line of the curve.
        base = 85 + level * 145
        # The middle of the drawing.
        middle = 615
        # A smooth bell from two curves.
        path = (
            # The left half goes up.
            f"M{middle - wide} {base}C{middle - wide / 2:g} {base} "
            # The top of the bell is in the middle.
            f"{middle - wide / 2.4:g} {base - high} {middle} {base - high}"
            # The right half goes down.
            f"S{middle + wide / 2:g} {base} {middle + wide} {base}"
        )
        # Filled in the colour of the state.
        figure.raw(
            # The shape breathes; its width is the message.
            f'<path class="breathe" d="{path}" fill="{KINDS[kind]}" fill-opacity=".3" '
            # The outline keeps the shape clear.
            f'stroke="{KINDS[kind]}" stroke-width="2"/>'
        )
    # The first event.
    figure.arrow("unseen", "uncertain", "first matches")
    # The second event.
    figure.arrow("uncertain", "sharp", "many matches", out_at=0.4, in_at=0.4, side="left")
    # The way back.
    figure.arrow("sharp", "uncertain", "new patch: drift", out="top", into="bottom", out_at=0.6, in_at=0.6, kind="risk")
    # Ready to be checked and written.
    return figure


# Short names of the models, for the figure, the table and the README.
MODELS = {
    # No draft at all.
    "side": "Side only, no draft",
    # The method of the first version, in time order.
    "first": "First version, in time order",
    # The famous rating.
    "elo": "Elo rating",
    # The choice of this project.
    "adopted": "Bradley-Terry with doubt (adopted)",
    # The richer model.
    "pairs": "The same plus 870 pair effects",
    # The limit that no model can pass on average.
    "truth": "Knowing the true chances",
}


# Figure 6: all models on the same unseen matches.
def comparison(results: dict[str, Any]) -> Figure:
    """Draw the difference in log loss between each model and the adopted one."""
    # The scores of all models.
    scores = results["scores"]
    # Three simple models that cannot be told apart, and one that can.
    # The share of the way from "no draft" to "truth" that is still open.
    left = -scores["truth"]["against_adopted"][0]
    # The whole way.
    whole = scores["side"]["against_adopted"][0] + left
    # The title follows the measured share, so it can never be out of date.
    title = tell(
        # Two findings in one sentence.
        "Three strength models tie; pair effects win by a hair, and {share} of the way to the truth stays open",
        # A whole percentage is enough for a title.
        share=percent(left / whole, 0),
    )
    # How to read the scale.
    how = "Points are differences in log loss on the same matches, lines are 95% intervals. Left is better."
    # All values in words.
    alt = join(
        # One fact for each model.
        [
            # The name and the difference with its interval.
            tell("{name}: {value}", name=words, value=gap(scores[name]["against_adopted"]))
            # In the order of the rows.
            for name, words in MODELS.items()
        ]
    )
    # One row for each model.
    figure = Figure("comparison", title, "Chart of real results", how, alt, 330)
    # The scale from -0.012 to +0.016.
    low, high, x, w = -0.012, 0.016, 290.0, 440.0

    # From a difference to a place on the canvas.
    def place(value: float) -> float:
        """Return the x position of a difference."""
        # A linear scale.
        return x + w * (value - low) / (high - low)

    # Zero is the adopted model.
    rule(figure, place(0), 10, place(0), 270, "core")
    # Colours by meaning.
    kinds = {"side": "external", "adopted": "core", "truth": "gold"}
    # One row for each model.
    for index, (name, words) in enumerate(MODELS.items()):
        # The height of the row.
        level = 30 + index * 44
        # The name on the left, in two lines when it is long.
        figure.text(20, level + 5, words, 14, INK, name == "adopted")
        # The value and the ends of the interval.
        value, down, up = scores[name]["against_adopted"]
        # The point with its line.
        whisker(figure, (place(value), place(down), place(up)), level, kinds.get(name, "app"))
    # Marks of the scale.
    for mark in (-0.01, -0.005, 0.0, 0.005, 0.01, 0.015):
        # A real minus sign.
        figure.text(place(mark), 294, f"{mark:+.3f}".replace("-", "−"), 13, INK_SOFT, anchor="middle")
    # The name of the scale.
    figure.text(place(0.002), 318, "Difference in log loss to the adopted model", 13, INK_SOFT, anchor="middle")
    # Ready to be checked and written.
    return figure


# Figure 7: does 60% mean 60%?
def reliability(results: dict[str, Any]) -> Figure:
    """Draw promised against observed win rates in ten groups."""
    # Ten groups of equal size.
    bins = results["reliability"]
    # The slope with its interval.
    centre, low, high = results["slope"]["adopted"]
    # The finding is the exaggeration.
    title = tell(
        # The slope is explained on the page and in the sources.
        "The model exaggerates a little here: calibration slope {slope}",
        # The interval belongs to the number.
        slope=f"{centre:.2f} ({low:.2f} to {high:.2f})",
    )
    # How to read the diagonal.
    how = "Each point is a tenth of the test matches. On the dashed line, promise and result agree."
    # All values in words.
    alt = join([tell("promised {p}, observed {o}", p=percent(p, 0), o=ends(o, 0)) for p, o in bins])
    # A square plot.
    figure = Figure("reliability", title, "Chart of real results", how, alt, 430)
    # The plot area.
    x, y, w, h = 150.0, 40.0, 460.0, 330.0
    # The scale of both axes.
    start, end = 0.3, 0.75
    # Marks at every tenth.
    marks = [((value / 100 - start) / (end - start), f"{value}%") for value in (30, 40, 50, 60, 70)]
    # Axes with their names.
    figure.axes(x, y, w, h, marks, marks, "Chance promised by the model", "Share of matches that blue won")

    # From a share to a place on the canvas.
    def across(value: float) -> float:
        """Return the x position of a chance."""
        # The same scale as the marks.
        return x + w * (value - start) / (end - start)

    # The second axis.
    def up(value: float) -> float:
        """Return the y position of a share."""
        # The canvas grows downwards.
        return y + h - h * (value - start) / (end - start)

    # A perfect forecast would put every point on this line.
    rule(figure, across(start), up(start), across(end), up(end), "external")
    # One point for each group.
    for promised, (value, down, top) in bins:
        # The place of the point.
        px = across(promised)
        # The interval is upright here.
        figure.raw(f'<path d="M{px:.1f} {up(down):.1f}V{up(top):.1f}" stroke="{KINDS["core"]}" stroke-width="2.2"/>')
        # The point is the observed share of the group.
        figure.raw(f'<circle class="breathe" cx="{px:.1f}" cy="{up(value):.1f}" r="6" fill="{KINDS["core"]}"/>')
    # Ready to be checked and written.
    return figure


# Figure 8: the trap of every tier list.
def trap(results: dict[str, Any]) -> Figure:
    """Draw how often each rule puts a rare champion first, and how often it is right."""
    # The table after one patch.
    early = results["first_places"][0]
    # How often luck wins the naive table.
    lucky = percent(early["is_rare"]["win_rate"][0], 0)
    # The finding with its number.
    title = tell("After one patch, the best win rate belongs to a rare champion in {share} of seasons", share=lucky)
    # How to read the bars.
    how = tell(
        # The neutral value keeps the reader from judging 33% as bad.
        "Shares of {worlds} simulated seasons. One in three champions is rare: 33% is neutral.",
        # The number of repeats behind each bar.
        worlds=str(results["worlds"]),
    )
    # The rules in words.
    rules = {"win_rate": "Highest win rate", "strength": "Highest estimate", "low": "Highest lower end"}
    # All values in words.
    alt = join(
        # One fact for each rule.
        [
            # Both shares for the rule.
            tell(
                # The sentence is the same for each rule.
                "{rule}: rare {rare}, truly top five {good}",
                # The words of the bar.
                rule=words,
                # How often the winner is a rare champion.
                rare=ends(early["is_rare"][name], 0),
                # How often the winner deserves its place.
                good=ends(early["in_top5"][name], 0),
            )
            # In the order of the figure.
            for name, words in rules.items()
        ]
    )
    # Two groups of three bars.
    figure = Figure("trap", title, "Failure and cure", how, alt, 300)
    # The first question.
    figure.text(20, 20, "The champion in first place is a rare one", 15, INK, True)
    # Red for the naive rule and mint for the careful one.
    kinds = {"win_rate": "risk", "strength": "app", "low": "core"}
    # Three bars on a scale from 0% to 100%.
    rows = [(rules[name], early["is_rare"][name][0], percent(early["is_rare"][name][0]), kinds[name]) for name in rules]
    # The first group.
    after = figure.bars(20, 34, 720, rows, 190, 1.0)
    # The second question.
    figure.text(20, after + 34, "The champion in first place is truly one of the best five", 15, INK, True)
    # The same rules and the same scale.
    rows = [(rules[name], early["in_top5"][name][0], percent(early["in_top5"][name][0]), kinds[name]) for name in rules]
    # The second group.
    figure.bars(20, after + 48, 720, rows, 190, 1.0)
    # Ready to be checked and written.
    return figure


# Figure 9: every champion with its doubt.
def forest(results: dict[str, Any]) -> Figure:
    """Draw estimates with intervals, sorted by raw win rate, beside the truth."""
    # The order of a fan site.
    rows = sorted(results["ranking"], key=lambda row: -row["win_rate"])
    # How many intervals hold the truth.
    held = sum(row["strength"][1] <= row["truth"] <= row["strength"][2] for row in rows)
    # How many champions are clearly different from the average.
    clear = sum(row["strength"][1] > 0 or row["strength"][2] < 0 for row in rows)
    # The finding for somebody who reads tier lists.
    title = tell(
        # "Clearly" means that the interval does not touch zero.
        "After a whole season only {clear} of {all} champions are clearly better or worse than the average",
        # Counted from the intervals above.
        clear=str(clear),
        # The size of the table.
        all=str(len(rows)),
    )
    # How to read the marks.
    how = tell(
        # The key names every mark of the figure.
        "By win rate. Lines: 95% intervals. Gold: truth, inside {held} of {all}. Orange: under {few} games.",
        # Counted from the truth.
        held=str(held),
        # The size of the table.
        all=str(len(rows)),
        # The border between rare and common.
        few="2,500",
    )
    # The ends of the table in words.
    alt = "Champions sorted by win rate, each one with its estimate, its interval and the truth."
    # One row for each champion.
    figure = Figure("forest", title, "Chart of real results", how, alt, 34 + 24 * len(rows) + 50)
    # The scale from -0.5 to +0.5.
    x, w = 260.0, 470.0

    # From a strength to a place on the canvas.
    def place(value: float) -> float:
        """Return the x position of a strength."""
        # Zero is in the middle.
        return x + w * (value + 0.5)

    # The lower end of the plot.
    bottom = 34 + 24 * len(rows)
    # The average champion.
    rule(figure, place(0), 24, place(0), bottom, "external")
    # Names of the columns.
    figure.text(20, 14, "Champion", 13, INK_SOFT)
    # The size of the evidence.
    figure.text(160, 14, "Games", 13, INK_SOFT, anchor="end")
    # The naive number.
    figure.text(240, 14, "Win rate", 13, INK_SOFT, anchor="end")
    # One row for each champion.
    for index, row in enumerate(rows):
        # The height of the row.
        level = 40 + 24 * index
        # The name opens the row, as in a printed table.
        figure.text(20, level + 5, row["name"], 13.5, INK)
        # Few games explain a wide line on the right.
        figure.text(160, level + 5, f"{row['games']:,}", 13, INK_SOFT, anchor="end")
        # The win rate.
        figure.text(240, level + 5, percent(row["win_rate"]), 13, INK_SOFT, anchor="end")
        # Rare champions have another colour.
        kind = "source" if row["games"] < 2500 else "core"
        # Value, low and high on the scale.
        value, low, high = (place(number) for number in row["strength"])
        # The point with its line.
        whisker(figure, (value, low, high), level, kind)
        # The truth is a small gold diamond.
        figure.raw(
            # A square turned by 45 degrees.
            f'<rect x="-4" y="-4" width="8" height="8" '
            # The place of the truth on the scale of the row.
            f'transform="translate({place(row["truth"]):.1f} {level}) rotate(45)" '
            # A dark border separates it from the point.
            f'fill="{KINDS["gold"]}" stroke="#0b0a09"/>'
        )
    # Marks of the scale.
    for mark in (-0.4, -0.2, 0.0, 0.2, 0.4):
        # A real minus sign.
        figure.text(place(mark), bottom + 20, f"{mark:+.1f}".replace("-", "−"), 13, INK_SOFT, anchor="middle")
    # The name of the scale.
    figure.text(place(0), bottom + 42, "Strength against the average (logit scale)", 13, INK_SOFT, anchor="middle")
    # Ready to be checked and written.
    return figure


# Figure 10: where the intervals can be trusted.
def coverage(results: dict[str, Any]) -> Figure:
    """Draw how often a 95% interval holds the truth, with and without hidden pair effects."""
    # Popular champions with hidden pair effects.
    weak = results["recovery"]["coverage"]["popular"][0]
    # The finding with its number.
    title = tell(
        # The quotation marks say that the name of the interval is not kept.
        "For popular champions a “95%” interval holds the truth only {share} of the time",
        # A whole percentage is enough for a title.
        share=percent(weak, 0),
    )
    # How to read the two colours.
    how = "Mint: the game has no pair effects, as the model assumes. Red: it has them. The dashed line is the promise."
    # All values in words.
    alt = join(
        # One fact for each group.
        [
            # Both cases for the group.
            tell(
                # The sentence is the same for each group.
                "{group}: {hidden} with pair effects, {clean} without",
                # The same words as beside the points.
                group=f"{group.capitalize()} champions",
                # The game that the model does not expect.
                hidden=ends(results["recovery"]["coverage"][group]),
                # The game that the model assumes.
                clean=ends(results["recovery_no_pairs"]["coverage"][group]),
            )
            # From rare to popular.
            for group in ("rare", "middle", "popular")
        ]
    )
    # Three groups with two rows each.
    figure = Figure("coverage", title, "Chart of real results", how, alt, 290)
    # The scale from 80% to 100%.
    x, w = 250.0, 470.0

    # From a share to a place on the canvas.
    def place(value: float) -> float:
        """Return the x position of a coverage."""
        # The scale starts at 80%, which is allowed for points but not for bars.
        return x + w * (value - 0.8) / 0.2

    # The promise is the word 95% in the name of the interval.
    rule(figure, place(0.95), 0, place(0.95), 226, "gold")
    # Three groups, from little evidence to much evidence.
    for index, group in enumerate(("rare", "middle", "popular")):
        # The height of the group.
        level = 24 + index * 76
        # The typical number of games.
        games = results["recovery"]["games"][group]
        # The name of the group.
        figure.text(20, level + 14, f"{group.capitalize()} champions", 14.5, INK, True)
        # The evidence behind it.
        figure.text(20, level + 34, tell("about {games} games", games=f"{games:,.0f}"), 13, INK_SOFT)
        # Two cases, one under the other.
        for shift, name, kind in ((6, "recovery_no_pairs", "core"), (32, "recovery", "risk")):
            # Value, low and high on the scale.
            value, low, high = (place(number) for number in results[name]["coverage"][group])
            # The point with its line.
            whisker(figure, (value, low, high), level + shift, kind)
    # Marks of the scale.
    for mark in (0.8, 0.85, 0.9, 0.95, 1.0):
        # Whole percentages keep the scale quiet.
        figure.text(place(mark), 248, percent(mark, 0), 13, INK_SOFT, anchor="middle")
    # The name of the scale.
    scale = tell("Share of intervals that hold the truth, {worlds} seasons", worlds=str(results["worlds"]))
    # Centred under its marks.
    figure.text(place(0.9), 272, scale, 13, INK_SOFT, anchor="middle")
    # Ready to be checked and written.
    return figure


# Figure 11: the advice.
def decision(results: dict[str, Any]) -> Figure:
    """Draw the questions that lead to a model."""
    # Gains by volume, with true pair effects.
    gains = {row["per_patch"]: row["gain"] for row in results["volume"] if row["true_pairs"] > 0}
    # The finding with its numbers.
    title = "Start with one strength for each champion; add pairs only when a test in time order says so"
    # How to read the shapes.
    how = "Answer from top to bottom. Violet: a question. Coloured boxes on the right: where to stop."
    # The questions in words.
    alt = "No interval needed: Elo. Too few matches for pairs: Bradley-Terry with doubt. Otherwise test pair effects."
    # Three questions and four ends.
    figure = Figure("decision", title, "Decision", how, alt, 420)
    # The first question.
    figure.box("ask", 40, 10, 300, 80, "app", "Is a chance enough, without an interval?", "", icon="chart")
    # The simple end.
    figure.box("elo", 480, 10, 250, 80, "source", "Elo rating", "ties here, no intervals", icon="retry")
    # The second question.
    words = "Do you have 1,000 matches for each patch?"
    # Same width as the other questions.
    figure.box("volume", 40, 160, 300, 90, "app", words, "for 30 champions", icon="database")
    # What the measurements say for small volumes.
    small = tell("at 300, pairs changed log loss by {change}", change=f"{-gains[300][0]:+.4f}")
    # The adopted model.
    figure.box("simple", 480, 160, 250, 90, "core", "Bradley-Terry with doubt", small, icon="tick", focus=True)
    # The third question.
    words = "Do pairs win on later patches?"
    # Same width as the other questions.
    figure.box("test", 40, 320, 300, 90, "app", words, "and is the gain worth 870 numbers?", icon="clock")
    # The rich model.
    large = tell("at 1,000 they changed it by {change}", change=f"{-gains[1000][0]:+.4f}".replace("-", "−"))
    # The last end.
    figure.box("pairs", 480, 320, 250, 90, "gold", "Add pair effects", large, icon="layers")
    # Yes: stop at Elo.
    figure.arrow("ask", "elo", "yes", out="right", into="left")
    # No: go on.
    figure.arrow("ask", "volume", "no")
    # Not enough data: stop at the simple model.
    figure.arrow("volume", "simple", "no", out="right", into="left")
    # Enough data: test the pairs.
    figure.arrow("volume", "test", "yes")
    # The gain is real and useful.
    figure.arrow("test", "pairs", "yes", out="right", into="left")
    # Ready to be checked and written.
    return figure


# The table of the README and the page comes from one function, so they cannot differ.
def score_rows(results: dict[str, Any]) -> list[list[str]]:
    """Return one row for each model: name, log loss, Brier score, accuracy and difference."""
    # One row for each model, in the order of the figure.
    return [
        # Texts, ready to be shown.
        [
            # The name of the model.
            words,
            # The score that decides.
            f"{results['scores'][name]['log_loss'][0]:.4f}",
            # The squared distance.
            f"{results['scores'][name]['brier'][0]:.4f}",
            # The popular score with its interval.
            ends(results["scores"][name]["accuracy"]),
            # The paired difference; the adopted model is the reference.
            "reference" if name == "adopted" else gap(results["scores"][name]["against_adopted"]),
        ]
        # The names come from one place.
        for name, words in MODELS.items()
    ]


# Header of that table.
SCORE_HEADER = ["Forecast", "Log loss", "Brier", "Accuracy (95% interval)", "Log loss against adopted"]


# The texts of the page live in a data file; only the numbers come from here.
def texts(results: dict[str, Any]) -> dict[str, Any]:
    """Return the texts of the page and the README tables, with every number filled in."""
    # Experiments with and without pair effects.
    with_pairs, without = results["recovery"], results["recovery_no_pairs"]
    # Which champion comes first in a table after one patch?
    rare = results["first_places"][0]["is_rare"]
    # The adopted model on the test patches.
    accuracy = results["scores"]["adopted"]["accuracy"][0]
    # Names in braces in page.json are replaced by these texts.
    numbers = {
        # The limit of every model that sees only the draft.
        "ceiling": percent(results["ceiling_accuracy"]),
        # The same without a decimal, for sentences.
        "ceiling0": percent(results["ceiling_accuracy"], 0),
        # What the adopted model reaches.
        "accuracy": percent(accuracy),
        # Again without a decimal.
        "accuracy0": percent(accuracy, 0),
        # The size of the test.
        "matches": f"{results['test_matches']:,}",
        # How often luck wins the early table.
        "rare": ends(rare["win_rate"]),
        # For the headline card.
        "rare0": percent(rare["win_rate"][0], 0),
        # The careful rule for the same table.
        "rare_low": ends(rare["low"]),
        # Coverage where the model is wrong about the game.
        "popular": ends(with_pairs["coverage"]["popular"]),
        # For the headline card.
        "popular0": percent(with_pairs["coverage"]["popular"][0], 0),
        # Coverage where the model is right about the game.
        "popular_clean": ends(without["coverage"]["popular"]),
        # The part of the variance that a draft holds.
        "share": percent(results["draft_share"]),
        # Calibration in the main season.
        "slope": "{:.2f} ({:.2f} to {:.2f})".format(*results["slope"]["adopted"]),
        # Calibration without the luck of one season.
        "slope_worlds": "{:.2f} ({:.2f} to {:.2f})".format(*with_pairs["slope"]),
        # How many seasons are behind the averages.
        "worlds": str(results["worlds"]),
        # The flattery of a shuffled test.
        "shuffled": gap(results["shuffled_gain"]),
        # The estimated advantage of blue.
        "side": "{:.3f} ({:.3f} to {:.3f})".format(*results["side"]["estimate"]),
        # And its true value.
        "side_truth": str(results["side"]["truth"]),
    }

    # Texts are nested in lists and dictionaries.
    def fill(value: Any) -> Any:
        """Replace the names in braces in every text of a nested value."""
        # Lists keep their order.
        if isinstance(value, list):
            # The same rule for each item.
            return [fill(item) for item in value]
        # One word is the name of a file or a single value, so there is no sentence to translate.
        if " " not in value:
            # `say` still changes the separators of the value.
            return value.format(**numbers)
        # Everything else is a sentence; an unknown name stops the build with a KeyError.
        return tell(value, **numbers)

    # The file with the texts.
    raw = json.loads((DOCS / "site" / "page.json").read_text(encoding="utf-8"))
    # Every section, filled in.
    return {name: fill(value) for name, value in raw.items()}


# Header of the table of findings.
FACT_HEADER = ["Question", "Answer (95% interval)", "Note"]


# The template needs typed parts, so the lists become tuples here.
def page(results: dict[str, Any]) -> Page:
    """Return the content of the page."""
    # All texts with their numbers.
    text = texts(results)
    # The caption says which matches are behind the table.
    scores = tell(
        # The caption says which matches count.
        "Forecasts on patches 7 to 12: {matches} matches that no choice has seen",
        # The size of the test.
        matches=f"{results['test_matches']:,}",
    )
    # The folder of the decision records on the site of the code.
    records = f"{REPO}/blob/main/docs/adr"
    # Modules in the order in which a newcomer should read them.
    modules = ["matches", "ratings", "scoring", "world", "study"]
    # All parts, in the order of the page.
    return Page(
        # The question of the project.
        title=text["title"],
        # The answer in a few sentences.
        lead=text["lead"],
        # The link at the top.
        repo=REPO,
        # The name of the opening scene.
        hero="hero",
        # Four numbers for a reader with one minute.
        numbers=[(value, meaning, source) for value, meaning, source in text["numbers"]],
        # Figures with what to take from each.
        figures=[(name, caption) for name, caption in text["figures"]],
        # The browser version comes last.
        code=[*[f"src/lol_win/{name}.py" for name in modules], "docs/site/simulator.js"],
        # The same tables as in the README.
        results=[(scores, SCORE_HEADER, score_rows(results)), ("Other findings", FACT_HEADER, text["facts"])],
        # What the reader must not conclude.
        limits=text["limits"],
        # Links to the records in the repository.
        decisions=[(number, choice, why, f"{records}/{file}") for number, choice, why, file in text["decisions"]],
        # The title over the simulator.
        simulator_title=text["simulator"],
    )


# All documents of one language as text, so a test can compare them without writing.
def build(write: bool = True) -> dict[Path, str]:
    """Return every generated file in the current language; write them when asked."""
    # The numbers behind all documents.
    results = json.loads((DOCS / "results.json").read_text(encoding="utf-8"))
    # Every figure, in reading order.
    figures = [
        # The opening scene and the question.
        *(hero(results), ceiling_chart(results), before_after(results), containers()),
        # How it works and how it compares.
        *(forecast_sequence(), belief_states(), comparison(results), reliability(results)),
        # What can go wrong, and the advice.
        *(trap(results), forest(results), coverage(results), decision(results)),
    ]
    # svg() stops here when a figure is hard to read, in any language.
    files = {figures_folder() / f"{figure.name}.svg": figure.svg() for figure in figures}
    # The page reads the figures from the disk, so they are written first.
    if write:
        # The folder of the second language may be new.
        figures_folder().mkdir(parents=True, exist_ok=True)
        # One file for each figure.
        for path, text in files.items():
            # The same line ends on every system.
            path.write_text(text, encoding="utf-8", newline="\n")
    # The weights go inside the page, so that it opens without a server.
    weights = (DOCS / "weights.json").read_text(encoding="utf-8").strip()
    # The mark in simulator.html is replaced once.
    files[page_file()] = render(page(results)).replace("WEIGHTS_JSON", weights)
    # The page is written last.
    if write:
        # The Portuguese page has its own folder.
        page_file().parent.mkdir(exist_ok=True)
        # The same line ends on every system.
        page_file().write_text(files[page_file()], encoding="utf-8", newline="\n")
    # The caller can compare or ignore them.
    return files


# The command line version.
def main() -> int:
    """Write all documents in both languages, and say where the page is."""
    # English first, because it is the default.
    for code in LANGUAGES:
        # Everything inside the block uses this language.
        with language(code):
            # The number of files is a quick check for the reader.
            print(f"{code}: {len(build())} files written.")
    # A half-translated page is a fault, so the build says what to add.
    if missing:
        # These lines can be copied into docs/site/words.json.
        print(json.dumps(dict.fromkeys(missing, ""), indent=1, ensure_ascii=False))
        # The code tells `tasks.py` that something is wrong.
        return 1
    # A file address opens in any browser, with no server.
    print(f"Open this page: {(DOCS / 'index.html').as_uri()}")
    # Zero means success for the shell.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # The exit code reaches tasks.py and the CI.
    sys.exit(main())
