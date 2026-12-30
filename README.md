**English** | [Português](README.pt-BR.md)

![Two mirrored constellations of five abstract sigils face each other over a glowing river](docs/img/hero.svg)

# How much of a match is decided by the draft?

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/lol-win-prediction/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/lol-win-prediction/pt/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/lol-win-prediction/ci.yml?branch=main&style=for-the-badge&label=tests&labelColor=0b0a09)](https://github.com/sophie-pyxis/lol-win-prediction/actions/workflows/ci.yml)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Community project.** Built by Mário Vasconcelos and Sophie Pyxis for the Dados de Fato community challenge on digital games, and rebuilt in 2026 with synthetic data. I have 12+ years in data, including research, and have led and hired data teams.

> **Why this repository was rebuilt.** It replaces an earlier version made with Mário Vasconcelos. In 2026 I rebuilt the architecture, code, tests and documentation with the standards I learned in practice and now teach as a mentor. The result is a case to study, present and discuss.

**Not affiliated with Riot Games**, which does not endorse or sponsor this project. No real match, name, logo or picture of the game is used.

**[Open the interactive page](https://sophie-pyxis.github.io/lol-win-prediction/)**: draft two teams, and see the chance, its interval and the truth. It has a switch to Portuguese.

## In one minute

Two teams pick five champions each. What is the chance that blue wins, before the match starts?

The first version answered with an accuracy of 70%. That number came from an invented world with very uneven champions. In a more even world, a perfect reader of drafts would be right in 58% of the matches, and this model reaches 56%.

So the useful answer is not the favourite. It is a chance that keeps its promise, with an interval that says how much we know. This matters most for rankings. After one patch, the best win rate belongs to a rare champion in 72% of the simulated seasons.

![The best possible accuracy depends on how uneven the champions are](docs/img/ceiling.svg)

## Run it

You need Python 3.12 or newer. No account, no key and no Docker.

```sh
git clone https://github.com/sophie-pyxis/lol-win-prediction.git
cd lol-win-prediction
make up
```

Without `make`, or on Windows: `python3 tasks.py up`.

The first run installs the locked packages. Then the study runs in about a minute and prints the address of the page on your computer.

| Command | What it does |
|---|---|
| `make up` | Runs the study and draws all documents |
| `make test` | Runs all tests, without the network |
| `make lint` | Checks style, types and the explanation of every line |
| `make demo` | Runs only the study |
| `make docs` | Draws only the documents |

## How it works

![The forecast of a patch is written down before any of its results is read](docs/img/sequence.svg)

1. `matches.py` joins three raw tables. It refuses impossible matches and counts them.
2. `ratings.py` holds a belief about each champion: a strength and a doubt. It forecasts a patch, and only then learns from it.
3. `scoring.py` judges the forecasts, always with an interval.
4. `study.py` compares the models and tests them against the known truth.

![A shuffled test shows the future to the model; the new test does not](docs/img/time-order.svg)

## Results

9,000 simulated matches on patches 7 to 12, which no choice has seen. Lower log loss is better.

| Forecast | Log loss | Brier | Accuracy (95% interval) | Log loss against adopted |
| --- | --- | --- | --- | --- |
| Side only, no draft | 0.6931 | 0.2500 | 50.8% (49.8% to 51.9%) | +0.0112 (+0.0076 to +0.0149) |
| First version, in time order | 0.6827 | 0.2449 | 55.6% (54.6% to 56.6%) | +0.0009 (−0.0004 to +0.0022) |
| Elo rating | 0.6820 | 0.2445 | 55.9% (54.9% to 56.9%) | +0.0002 (−0.0007 to +0.0010) |
| Bradley-Terry with doubt (adopted) | 0.6818 | 0.2444 | 56.2% (55.2% to 57.3%) | reference |
| The same plus 870 pair effects | 0.6810 | 0.2440 | 56.0% (55.0% to 57.0%) | −0.0008 (−0.0013 to −0.0002) |
| Knowing the true chances | 0.6741 | 0.2406 | 57.5% (56.5% to 58.6%) | −0.0077 (−0.0104 to −0.0051) |

Three models of champion strength cannot be told apart. Pair effects help a little. The adopted model wins by its intervals, not by its score.

![Differences between the models, with intervals](docs/img/comparison.svg)

| Question | Answer (95% interval) | Note |
| --- | --- | --- |
| Best possible accuracy from the draft | 58.3% | nobody can beat it on average |
| Share of the variance of the result that the draft explains | 3.9% | the rest is not in the draft |
| Calibration slope in this season | 0.84 (0.73 to 0.96) | 1 is right |
| Calibration slope, average of 200 small seasons | 0.91 (0.90 to 0.92) | a mild exaggeration |
| Truth inside the interval, popular champions, game without pair effects | 96.8% (96.0% to 97.6%) | the promise is 95% |
| Truth inside the interval, popular champions, game with pair effects | 86.5% (84.9% to 88.0%) | the promise is 95% |
| Best win rate after one patch belongs to a rare champion | 71.5% (65.2% to 77.8%) | 33% would be neutral |
| The same, ranking by the lower end of the interval | 5.5% (2.3% to 8.7%) | 33% would be neutral |
| Log loss hidden by a shuffled test | +0.0017 (+0.0006 to +0.0028) | same settings, same matches |
| Side advantage of blue, true value 0.1 | 0.047 (0.017 to 0.077) | in this season the interval misses |

![After one patch, the best win rate usually belongs to a rare champion](docs/img/trap.svg)

`python tasks.py demo` writes these numbers to [docs/results.json](docs/results.json), and a test compares both tables with that file.

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-one-row-per-match.md) | One row per match | Ten rows of one match are not ten facts |
| [0004](docs/adr/0004-typed-keys-and-counted-refusals.md) | Typed keys and counted refusals | A wrong join runs without an error |
| [0005](docs/adr/0005-dynamic-bradley-terry.md) | A belief for each champion, updated by patch | Rankings need intervals, and the game changes |
| [0006](docs/adr/0006-time-order-and-proper-scores.md) | Test in time order, judge by log loss | A shuffled test shows the future |
| [0007](docs/adr/0007-no-pair-effects.md) | No pair effects in the adopted model | The gain is real and too small |
| [0008](docs/adr/0008-simulated-matches-only.md) | Only simulated matches | The truth is known, and no data licence is needed |

Decisions [0002](docs/adr/0002-validated-join.md) and [0003](docs/adr/0003-linear-signed-features.md) were replaced. Their records say why.

## Limits

- All matches are simulated. No number here describes the real game.
- Spread, drift and pair effects are assumptions. Another choice gives another ceiling.
- Players, roles, bans and pick order are missing. Published work reaches about 75% when it adds the experience of each player with the champion ([sources](docs/references.md)).
- Popular champions have intervals that are too short when pair effects exist. This is measured, not repaired.
- In this season the interval of the side advantage misses the true value. Over 200 seasons it holds the truth in about 95% of them, as it should.
- The same seed can give slightly different digits on another processor or another NumPy version.

## Read the code

Start with `src/lol_win/matches.py`, then `ratings.py`, `scoring.py`, `world.py` and `study.py`. Every line has its reason beside it. The page shows the same reasons when you point at a line.

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, and quality attributes with their evidence |
| [Decisions](docs/adr) | Context, options refused, and the sign that it is time to change |
| [Mentoring guide](docs/mentoring.md) | Questions for seniors, principal engineers and architects, and the same ideas in other repositories |
| [Sources](docs/references.md) | Papers, a dissertation, standards and official documentation |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-promotion-experiment"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-promotion-experiment/main/docs/img/hero.svg" width="100%" alt="Two market stalls at dusk; the busy one loses coins through a hole while a curtain hides the scales"></a><br><b><a href="https://github.com/sophie-pyxis/case-promotion-experiment">Which discount pays?</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/hero.svg" width="100%" alt="Paper lanterns rise from a night market into five constellations, from one star to five"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp">Star rating from review text</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/hero.svg" width="100%" alt="Three identical letters fly into a glowing dial and a single seal comes out"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api">Credit scoring API</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence and credits

[MIT](LICENSE). Written by Mário Vasconcelos and Sophie Pyxis.

League of Legends is a trademark of Riot Games, Inc. This project only studies a general five-against-five draft, and has no link with the company.
