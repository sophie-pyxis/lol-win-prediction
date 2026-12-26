"""One row per match, from the three source tables, plus a synthetic version of them."""

from __future__ import annotations

import numpy as np
import pandas as pd

ROLES = ("TOP", "JUNGLE", "MID", "BOT", "SUPPORT")


def synthetic(matches: int = 6000, champions: int = 40, seed: int = 5):
    """Tables with the shape of the original dataset and a known strength per champion."""
    rng = np.random.default_rng(seed)
    strength = rng.normal(0, 0.45, champions)
    people, stats = [], []
    for match in range(matches):
        picks = rng.choice(champions, 10, replace=False)
        edge = strength[picks[:5]].sum() - strength[picks[5:]].sum()
        blue_wins = rng.random() < 1 / (1 + np.exp(-edge))
        for player, champion in enumerate(picks):
            person = match * 10 + player
            people.append((person, match, player + 1, champion, ROLES[player % 5]))
            stats.append((person, int(blue_wins == (player < 5))))
    participants = pd.DataFrame(people, columns=["id", "matchid", "player", "championid", "role"])
    return participants, pd.DataFrame(stats, columns=["id", "win"]), strength


def match_table(participants: pd.DataFrame, stats: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Champion columns are +1 for blue and -1 for red. The target is a blue win.

    `stats.id` is the participant, not the match. Joining it to `matchid` runs without an error
    and gives each player the result of somebody else.
    """
    rows = participants.merge(stats, on="id", validate="one_to_one")
    rows["blue"] = rows["player"] <= 5
    winners = rows.groupby(["matchid", "blue"])["win"].agg(["min", "max", "size"]).reset_index()
    complete = winners.groupby("matchid").agg(
        teams=("blue", "size"), low=("size", "min"), high=("size", "max")
    )
    bad = complete.query("teams != 2 or low != 5 or high != 5").index
    split = winners.loc[winners["min"] != winners["max"], "matchid"]
    rows = rows[~rows["matchid"].isin(bad.union(pd.Index(split)))]
    rows["side"] = np.where(rows["blue"], 1, -1)
    features = rows.pivot_table(
        index="matchid", columns="championid", values="side", aggfunc="sum", fill_value=0
    )
    target = rows[rows["blue"]].groupby("matchid")["win"].first().reindex(features.index)
    return features, target
