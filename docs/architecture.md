**English** | [Português](pt-BR/architecture.md)

# Architecture

One Python process, one numeric library, no network. The study reads nothing from outside and writes two files.

![The modules, the files and the path of the truth](img/containers.svg)

## Who reads what

The views follow the idea of ISO/IEC/IEEE 42010: a reader, a concern, and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Player | Can I trust a tier list? | [The ranking trap](img/trap.svg), and the simulator on the page |
| Product owner | What is the best accuracy we can promise? | [The ceiling](img/ceiling.svg) |
| Data scientist | Is the test honest, and are the chances calibrated? | [Time order](img/time-order.svg), [reliability](img/reliability.svg), [coverage](img/coverage.svg) |
| Data engineer | Which key joins what, and what is refused? | `matches.py` and [ADR 0004](adr/0004-typed-keys-and-counted-refusals.md) |
| Architect | What depends on what, and when does it change? | Containers above, and the [decisions](adr) |

## The life of a belief

![A belief gets sharper with matches and weaker with patches](img/states.svg)

## Rules that hold the design together

1. The truth of the simulated game goes only to the scoring. The models receive `Matches`, which has no field for it.
2. `walk()` is the only loop over time. It forecasts first and learns later.
3. Numbers in documents come from `docs/results.json`. Tests compare the README, the figures and the page with it.
4. The browser repeats the forecast from exported weights. A test runs 300 drafts in both languages.

Rules, storage and interface are not split into layers. There is no database and no service, so layers would only add files.

## Quality attributes

Names from ISO/IEC 25010. Each one has its evidence.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | The posterior is checked against its definition | `test_the_belief_sits_at_the_top_of_the_posterior` |
| Functional correctness | No forecast sees its own future | `test_no_forecast_uses_a_result_of_its_own_patch_or_later` |
| Functional correctness | Browser and Python agree | `test_browser_and_python_give_the_same_answer` |
| Reliability | Impossible matches are refused and counted | `test_a_match_where_both_sides_won_is_refused` and its neighbours |
| Reliability | Rare and unseen champions keep wide intervals | `test_an_unseen_champion_has_the_widest_interval` |
| Performance efficiency | Learning works on one patch at a time, never on the whole history again | the whole study runs in about a minute on an Apple laptop |
| Security | Nothing leaves the computer | `no_network` in `tests/conftest.py`, `test_the_page_loads_nothing_from_outside` |
| Maintainability | Every line has a reason, types are strict | `python tasks.py lint` |
| Interaction capability | Keyboard, phone, reduced motion | checked in a browser at 1440 and 390 pixels |

## What grows, and how

| If this grows ten times | What happens |
|---|---|
| Matches | Memory for one table of drafts grows ten times; the learning step stays the same size |
| Champions | The simple model stays small: 301 effects. The pair model reaches 90,001 effects and no longer fits this method |
| Patches | The time grows in proportion, and the memory for beliefs too |

## What the simulation does not reproduce

Players and their skill, roles, bans, pick order, draws and abandoned matches, players who return, and a link between popularity and strength. Rate limits, permissions and delays of a real data service are missing too.

## Where it would sit in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology Architecture |
| Decision records | E, Opportunities and Solutions |
| Tests and CI | G, Implementation Governance |
| "Time to change" in each record | H, Architecture Change Management |
