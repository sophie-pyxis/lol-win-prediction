"""Keep the page, the README and the browser in step with Python.

What it does: rebuilds all documents in memory, reads the README and runs the simulator in node.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    results.json -> build(write=False) -> same as the committed files?
    random drafts -> Python and node -> same chance and interval?
"""

# Results, weights and the answers of node are JSON.
import json

# Links and sources are found by pattern.
import re

# Node is optional, so the test looks for it first.
import shutil

# Node runs as a separate program.
import subprocess

# Any describes the nested results.
from typing import Any

# Random drafts and matrix work.
import numpy as np

# pytest skips the browser test when node is missing.
import pytest

# The builder under test; pyproject.toml puts the tools folder on the path.
from build_docs import DOCS, SCORE_HEADER, build, score_rows, texts

# The switch between the languages, and the texts without a translation.
from words import LANGUAGES, language, missing, say

# Python makes the same forecast from the same weights.
from lol_win.ratings import Z95, columns

# The real rules of the simulated game, for the truth in the browser.
from lol_win.study import PER_PATCH, SEED, TRUE_PAIRS

# The simulated game itself.
from lol_win.world import CHAMPIONS, World, sigmoid

# English first, as on GitHub.
NAMES = ("README.md", "README.pt-BR.md")
# The red team that the simulator shows first.
RED = np.array([[11, 20, 27, 4, 7]])
# The first page of the project in each language.
README = {code: (DOCS.parent / name).read_text(encoding="utf-8") for code, name in zip(LANGUAGES, NAMES, strict=True)}
# The numbers behind it.
RESULTS: dict[str, Any] = json.loads((DOCS / "results.json").read_text(encoding="utf-8"))


# Old figures beside new numbers would be worse than no figures.
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_documents_are_up_to_date(code: str) -> None:
    """Every generated file equals the committed one, and every text has a translation."""
    # Everything inside the block uses this language.
    with language(code):
        # Nothing is written here.
        for path, text in build(write=False).items():
            # The path shows which file has to be built again.
            assert path.read_text(encoding="utf-8") == text, f"run `python tasks.py docs`: {path}"
    # A gap would show English words on the Portuguese page.
    assert missing == []


# A lost value in a translation would show a sentence without its number.
def test_translations_keep_every_value() -> None:
    """English and Portuguese sentences have the same names in braces."""
    # All sentences of this repository.
    pairs = json.loads((DOCS / "site" / "words.json").read_text(encoding="utf-8"))
    # One pair at a time.
    for english, portuguese in pairs.items():
        # The order may change with the grammar, so sets are compared.
        assert set(re.findall(r"{\w+}", english)) == set(re.findall(r"{\w+}", portuguese)), english


# The page must open on a plane.
@pytest.mark.parametrize("name", ["index.html", "pt/index.html"])
def test_the_page_loads_nothing_from_outside(name: str) -> None:
    """No script, style, font or picture comes from another place."""
    # The whole page as text.
    page = (DOCS / name).read_text(encoding="utf-8")
    # Anything that a browser would fetch by itself; a data address is already inside the page, as the fonts are.
    assert not re.findall(r'\bsrc=|<link\b|@import|url\(\s*["\']?(?!#|data:)', page)


# A number in the README that nobody can repeat is a rumour.
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_readme_tables_equal_the_results(code: str) -> None:
    """Both tables of each README are the ones that Python writes."""
    # Everything inside the block uses this language.
    with language(code):
        # All models first, then the other findings.
        for row in [SCORE_HEADER, *score_rows(RESULTS), *texts(RESULTS)["facts"]]:
            # A row of the README, as Markdown writes it.
            assert f"| {' | '.join(say(cell) for cell in row)} |" in README[code], row


# Sentences quote numbers too, and they go stale more easily than tables.
def test_the_sentences_of_the_readme_quote_the_results() -> None:
    """The three numbers of the opening text are the measured ones, in both languages."""
    # The same texts as on the page.
    lead, card = texts(RESULTS)["lead"], texts(RESULTS)["numbers"][2][0]
    # The ceiling and the accuracy, in the order of the sentence.
    best, reached = re.findall(r"\d+%", lead)
    # One sentence of the README holds both.
    assert f"right in {best} of the matches, and this model reaches {reached}" in README["en-GB"]
    # The trap has its own sentence.
    assert f"rare champion in {card} of the simulated seasons" in README["en-GB"]
    # The same claim in Portuguese.
    assert f"acertaria {best} das partidas, e este modelo chega a {reached}" in README["pt-BR"]
    # And the same trap.
    assert f"campeão raro em {card} das temporadas simuladas" in README["pt-BR"]


# The credit and the notice belong to every public text.
def test_both_authors_and_the_notice_are_visible() -> None:
    """Every README and page names both authors and denies any link with Riot Games."""
    # The two English texts.
    for text in (README["en-GB"], (DOCS / "index.html").read_text(encoding="utf-8")):
        # The order of the names is the one of the licence, and the notice uses fixed words.
        assert "Mário Vasconcelos and Sophie Pyxis" in text and "Not affiliated with Riot Games" in text
    # The two Portuguese texts.
    for text in (README["pt-BR"], (DOCS / "pt" / "index.html").read_text(encoding="utf-8")):
        # The same two facts.
        assert "Mário Vasconcelos e Sophie Pyxis" in text and "Sem vínculo com a Riot Games" in text


# A document that exists in one language only would break the switch at its top.
def test_every_document_exists_in_both_languages() -> None:
    """docs/ and docs/pt-BR/ hold the same documents, each with a switch and with working links."""
    # Documents by their path under docs/, without the Portuguese folder.
    english = {path.relative_to(DOCS) for path in DOCS.rglob("*.md") if "pt-BR" not in path.parts}
    # The same for the Portuguese folder.
    assert english == {path.relative_to(DOCS / "pt-BR") for path in (DOCS / "pt-BR").rglob("*.md")}
    # Every document of the repository.
    for path in [*DOCS.rglob("*.md"), *(DOCS.parent / name for name in NAMES)]:
        # The whole text, because links can be anywhere.
        text = path.read_text(encoding="utf-8")
        # The first line leads to the other language.
        assert "[Português]" in text.splitlines()[0] or "[English]" in text.splitlines()[0], path
        # Links to files, without the ones to the web and to a place on the same page.
        for link in re.findall(r"\]\((?!http|#)([^)#]+)", text):
            # A broken link would send the reader to an error page.
            assert (path.parent / link).exists(), f"{path}: {link}"


# Node takes the file of the page, runs it on many drafts and prints the answers.
SCRIPT = """
const { predict, truth, bestFive } = require(process.argv[1]);
const { data, drafts } = JSON.parse(require("fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(drafts.map(([moment, blue, red]) => [
  ...Object.values(predict(data.moments[moment], blue, red)), truth(data.truth, data.moments[moment].truth, blue, red)])
  .concat([bestFive(data.moments[0], "win_rate"), bestFive(data.moments[0], "low")])));
"""


# The reader plays with JavaScript, and the study was done in Python.
@pytest.mark.skipif(shutil.which("node") is None, reason="node is an optional test tool")
def test_browser_and_python_give_the_same_answer() -> None:
    """300 random drafts have the same chance, interval and truth in both languages."""
    # The weights that are inside the page.
    data = json.loads((DOCS / "weights.json").read_text(encoding="utf-8"))
    # A fixed seed makes a failure repeatable.
    dice = np.random.default_rng(8)
    # Ten different champions for each draft.
    picks = np.array([dice.permutation(CHAMPIONS)[:10] for _ in range(300)])
    # The three moments take turns.
    drafts = [[index % 3, row[:5], row[5:]] for index, row in enumerate(picks.tolist())]
    # The simulator file, exactly as the page has it.
    command = ["node", "-e", SCRIPT, str(DOCS / "site" / "simulator.js")]
    # The drafts go in through standard input.
    text = json.dumps({"data": data, "drafts": drafts})
    # A crash in the script fails the test.
    done = subprocess.run(command, input=text, capture_output=True, text=True, encoding="utf-8", check=True)
    # Four numbers for each draft, then two teams.
    *answers, naive, careful = json.loads(done.stdout)
    # The same table of effects as in the model.
    table = columns(picks[:, :5], picks[:, 5:])
    # The patch of each draft, counted from zero.
    patch = np.array([data["moments"][moment]["patches"] - 1 for moment, _, _ in drafts])
    # The truth of the main world; playing first is not needed for it.
    known = World(SEED, pairs=TRUE_PAIRS).chance(patch, picks[:, :5], picks[:, 5:])
    # One draft at a time.
    for index, (moment, _, _) in enumerate(drafts):
        # The weights of this moment.
        weights = data["moments"][moment]
        # The effects that act in this draft.
        row = table[index]
        # The best guess.
        logit = row @ np.array(weights["mean"])
        # Half of the interval.
        margin = Z95 * np.sqrt(row @ np.array(weights["covariance"]) @ row)
        # Chance, lower end and upper end, as the browser returns them.
        expected = sigmoid(np.array([logit, logit - margin, logit + margin]))
        # Both languages use the same kind of number, so the difference is tiny.
        assert np.allclose(answers[index][:3], expected, atol=1e-12)
        # The exported truth is rounded, so a little more room is needed.
        assert answers[index][3] == pytest.approx(known[index], abs=2e-3)
    # The first moment, where the trap is deepest.
    early = data["moments"][0]
    # Champions that nobody has played count as zero, under every real win rate.
    rates = np.array(early["win_rate"]) * (np.array(early["games"]) > 0)
    # The naive team by its definition.
    assert naive == np.argsort(-rates, kind="stable")[:5].tolist()
    # The invitation of the page: this team promises much less after the whole season.
    promise = [sigmoid(columns(np.array([naive]), RED) @ np.array(moment["mean"]))[0] for moment in data["moments"]]
    # Ten points is the least that a reader would call "much".
    assert promise[0] - promise[-1] > 0.1
    # The mean minus half of the interval.
    low = np.array(early["mean"])[1:] - Z95 * np.sqrt(np.diag(np.array(early["covariance"])))[1:]
    # An unreleased champion cannot be chosen.
    low[np.array(early["games"]) == 0] = -np.inf
    # The careful team by its definition.
    assert careful == np.argsort(-low, kind="stable")[:5].tolist()


# The simulator names a size of history that must be true.
def test_the_moments_of_the_simulator_are_honest() -> None:
    """The last moment holds all clean matches, and no moment holds more than was played."""
    # The weights that are inside the page.
    moments = json.loads((DOCS / "weights.json").read_text(encoding="utf-8"))["moments"]
    # The end of the season.
    assert moments[-1]["matches"] == RESULTS["data"]["clean_matches"]
    # Every moment is at most as large as its patches allow.
    assert all(moment["matches"] <= moment["patches"] * PER_PATCH for moment in moments)
