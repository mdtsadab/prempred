import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from collections import defaultdict
import itertools

# ---------------- CONFIG ----------------
DATA_PATH = "backend/data/features/matches_features.csv"
OUTPUT_JSON = "backend/api/results_2025_26.json"

N_SIMULATIONS = 2000
RANDOM_SEED = 42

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

# ---------------- CURRENT TABLE ----------------
current_points = {
    "Arsenal": 42,
    "Man City": 40,
    "Aston Villa": 36,
    "Liverpool": 32,
    "Chelsea": 29,
    "Man United": 29,
    "Sunderland": 27,
    "Crystal Palace": 26,
    "Brentford": 26,
    "Fulham": 26,
}

# -----------------------------------------------


def build_result(row):
    if row["home_goals"] > row["away_goals"]:
        return 0
    elif row["home_goals"] < row["away_goals"]:
        return 2
    else:
        return 1


def main():
    np.random.seed(RANDOM_SEED)

    print("Loading data...")
    df = pd.read_csv(DATA_PATH)

    # Train on historical matches only
    hist = df.dropna(subset=FEATURE_COLS + ["home_goals", "away_goals"])
    hist["result"] = hist.apply(build_result, axis=1)

    X_train = hist[FEATURE_COLS]
    y_train = hist["result"]

    print("Training model...")
    model = XGBClassifier(
        n_estimators=300,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softprob",
        num_class=3,
        eval_metric="mlogloss",
        random_state=RANDOM_SEED,
    )
    model.fit(X_train, y_train)

    # Build team strength table (mean of recent features)
    team_strength = defaultdict(dict)
    for team in set(hist["home_team"]).union(hist["away_team"]):
        home_rows = hist[hist["home_team"] == team]
        away_rows = hist[hist["away_team"] == team]

        team_strength[team] = {
            "points": current_points.get(team, 0),
            "features": pd.concat([
                home_rows[[c for c in FEATURE_COLS if c.startswith("home_")]].rename(
                    columns=lambda x: x.replace("home_", "")
                ),
                away_rows[[c for c in FEATURE_COLS if c.startswith("away_")]].rename(
                    columns=lambda x: x.replace("away_", "")
                ),
            ]).mean()
        }

    teams = list(team_strength.keys())
    fixtures = list(itertools.permutations(teams, 2))

    winners = defaultdict(int)

    print("Running 2025–26 simulations...")
    for sim in range(N_SIMULATIONS):
        table = defaultdict(int, current_points)

        for home, away in fixtures:
            f = []
            for col in FEATURE_COLS:
                if col.startswith("home_"):
                    f.append(team_strength[home]["features"][col.replace("home_", "")])
                else:
                    f.append(team_strength[away]["features"][col.replace("away_", "")])

            match_probs = model.predict_proba(pd.DataFrame([f], columns=FEATURE_COLS))[0]
            outcome = np.random.choice([0, 1, 2], p=match_probs)

            if outcome == 0:
                table[home] += 3
            elif outcome == 1:
                table[home] += 1
                table[away] += 1
            else:
                table[away] += 3

        champion = max(table.items(), key=lambda x: x[1])[0]
        winners[champion] += 1

        if (sim + 1) % 200 == 0:
            print(f"Completed {sim + 1}/{N_SIMULATIONS}")

    results = (
        pd.DataFrame.from_dict(winners, orient="index", columns=["wins"])
        .sort_values("wins", ascending=False)
    )

    results["title_probability"] = results["wins"] / N_SIMULATIONS

    results.reset_index(inplace=True)
    results.rename(columns={"index": "team"}, inplace=True)

    results.to_json(OUTPUT_JSON, orient="records", indent=2)

    print("\n🏆 2025–26 Premier League Title Probabilities")
    print(results.head(10))


if __name__ == "__main__":
    main()
