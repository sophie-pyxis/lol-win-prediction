"""Win probability from the two line-ups."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split


@dataclass(frozen=True)
class WinModel:
    champions: tuple[int, ...]
    model: LogisticRegression

    @classmethod
    def fit(cls, features: pd.DataFrame, target: pd.Series) -> WinModel:
        return cls(tuple(features.columns), LogisticRegression().fit(features, target))

    def blue_win(self, blue: list[int], red: list[int]) -> float:
        picks = [*blue, *red]
        if len(blue) != 5 or len(red) != 5 or len(set(picks)) != 10:
            raise ValueError("each team needs five champions, and a champion appears once")
        unknown = sorted(set(picks) - set(self.champions))
        if unknown:
            raise ValueError(f"champions not seen in training: {unknown}")
        row = pd.DataFrame(0, index=[0], columns=list(self.champions))
        row[blue], row[red] = 1, -1
        return float(self.model.predict_proba(row)[0, 1])


def evaluate(features: pd.DataFrame, target: pd.Series) -> tuple[WinModel, dict[str, float]]:
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.25, random_state=0
    )
    fitted = WinModel.fit(x_train, y_train)
    chance = fitted.model.predict_proba(x_test)[:, 1]
    return fitted, {
        "matches in test": len(y_test),
        "accuracy": round(accuracy_score(y_test, chance > 0.5), 3),
        "accuracy of the most common side": round(max(y_test.mean(), 1 - y_test.mean()), 3),
        "auc": round(roc_auc_score(y_test, chance), 3),
        "brier": round(brier_score_loss(y_test, chance), 3),
    }


def main() -> None:
    from .data import match_table, synthetic

    participants, stats, _ = synthetic()
    model, scores = evaluate(*match_table(participants, stats))
    for name, value in scores.items():
        print(f"{name}: {value}")
    chance = model.blue_win([0, 1, 2, 3, 4], [5, 6, 7, 8, 9])
    print(f"example line-up, blue wins: {chance:.0%}")


if __name__ == "__main__":
    main()
