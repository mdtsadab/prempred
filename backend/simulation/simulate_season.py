import pandas as pd
import numpy as np
from xgboost import XGBClassifier

# -----------------------------
# Reproducibility
# -----------------------------
np.random.seed(42)

# -----------------------------
# Config
# -----------------------------
DATA_PATH = "backend/data/features/matches_features.csv"
N_SIMULATIONS = 1000

FEATURE_COLS = [
    "home_points_last_5",
    "away_points_last_5",
    "home_goals_for_last_5",
    "away_goals_for_last_5",
    "home_goals_against_last_5",
    "away_goals_against_last_5",
    "home_shots_last_5",
    "away_shots_last_5",
    "home_sot_last_5",
    "away_sot_last_5",
]

# -----------------------------
# Model training
# -----------------------------
def build_model(df):
    def outcome(row):
        if row["home_goals"] > row["away_goals"]:
            return 0   # home win
        elif row["home_goals"] < row["away_goals"]:
            return 2   # away win
        else:
            return 1   # draw

    df = df.copy()
    df["result"] = df.apply(outcome, axis=1)
    df = df.dropna(subset=FEATURE_COLS + ["result"])

    X = df[FEATURE_COLS].values
    y = df["result"].values

    model = XGBClassifier(
        objective="multi:softprob",
        num_class=3,
        n_estimators=300,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="mlogloss",
        random_state=42,
    )

    model.fit(X, y)
    return model, df

# -----------------------------
# Simulation
# -----------------------------
def main():
    print("Loading data...")
    df = pd.read_csv(DATA_PATH)

    print("Training model...")
    model, df = build_model(df)

    print("Precomputing probabilities...")
    X_all = df[FEATURE_COLS].values
    probs = model.predict_proba(X_all)

    home_teams = df["home_team"].values
    away_teams = df["away_team"].values

    winners = {}

    print("Running simulations...")
    for sim in range(N_SIMULATIONS):
        table = {}

        for i in range(len(probs)):
            home = home_teams[i]
            away = away_teams[i]
            p = probs[i]

            table.setdefault(home, 0)
            table.setdefault(away, 0)

            outcome = np.random.choice([0, 1, 2], p=p)

            if outcome == 0:
                table[home] += 3
            elif outcome == 1:
                table[home] += 1
                table[away] += 1
            else:
                table[away] += 3

        champion = max(table, key=table.get)
        winners[champion] = winners.get(champion, 0) + 1

        if (sim + 1) % 100 == 0:
            print(f"Completed {sim + 1}/{N_SIMULATIONS}")

    results = (
        pd.DataFrame.from_dict(winners, orient="index", columns=["wins"])
        .sort_values("wins", ascending=False)
    )
    results["probability"] = results["wins"] / N_SIMULATIONS

    print("\nTop 10 title probabilities:")
    print(results.head(10))

# -----------------------------
# Entrypoint
# -----------------------------
if __name__ == "__main__":
    main()
