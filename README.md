![Two teams of five shapes face each other above a bar that shows the chance of each side](docs/img/hero.svg)

# Win prediction from League of Legends line-ups

How much of a match is decided before it starts?

> **Community project.** Built by Mário Vasconcelos and Sophie Pyxis for the Dados de Fato community challenge on digital games, and rebuilt in 2026 with synthetic data. I have 12+ years in data, including research, and have led and hired data teams.

## In one minute

Given the ten champions of a match, what is the chance that the blue side wins? The first version joined results by match when the key was the participant, so players received the result of somebody else. This version fixes the join, predicts **one row per match**, and compares the model with always choosing the most common side.

### The error in one picture

![The wrong key ran without an error and gave a wrong winner](docs/img/join.svg)

### From two line-ups to a chance

![Blue is +1, red is -1, and one weight is the strength of a champion](docs/img/path.svg)

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-one-row-per-match.md) | One row per match | Ten rows of one match are not ten facts |
| [0002](docs/adr/0002-validated-join.md) | Joins declare what they expect | A wrong key ran without an error |
| [0003](docs/adr/0003-linear-signed-features.md) | Blue is +1 and red is -1 | Swapping the teams must swap the answer |

### Better than a coin?

![The line-up gives 19 points over the most common side](docs/img/score.svg)

## Results

On 6,000 synthetic matches:

| Measure | Value |
|---|---|
| Accuracy | 70.0% |
| Always the most common side | 50.9% |
| AUC | 0.770 |

Champion strength is simulated, so these numbers do not describe the real game.

## Run it

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
lol-win
pytest
```

## Limits

- No real matches in the repository. Check the terms of the source before adding them.
- The old web app and API are gone, together with their hosting.
- Not affiliated with Riot Games.

## Study it

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, C4 levels and quality attributes |
| [Decisions](docs/adr) | Context, decision, options refused and consequences |
| [Mentoring guide](docs/mentoring.md) | Questions for engineers and architects |
| [Sources](docs/references.md) | Papers, theses, books and standards behind the choices |

## Licence and credits

[MIT](LICENSE). Written by Mário Vasconcelos and Sophie Pyxis. Work goes straight to `main` in small commits, and CI checks each one.
