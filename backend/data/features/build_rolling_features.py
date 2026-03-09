import pandas as pd

INPUT_PATH = "backend/data/processed/matches_clean.csv"
OUTPUT_PATH = "backend/data/features/matches_features.csv"

ROLLING_WINDOW = 5

def build_team_history(df):
    home = df[[
        "date", "season", "matchweek",
        "home_team", "home_goals", "away_goals",
        "home_points", "home_shots", "home_sot"
    ]].copy()

    home.columns = [
        "date", "season", "matchweek",
        "team", "goals_for", "goals_against",
        "points", "shots", "sot"
    ]

    away = df[[
        "date", "season", "matchweek",
        "away_team", "away_goals", "home_goals",
        "away_points", "away_shots", "away_sot"
    ]].copy()

    away.columns = home.columns

    team_history = pd.concat([home, away])
    team_history.sort_values(["team", "date"], inplace=True)

    return team_history


def add_rolling_features(team_history):
    rolling = (
        team_history
        .groupby("team")
        .rolling(ROLLING_WINDOW, on="date")
        .mean()
        .reset_index()
    )

    rolling = rolling.rename(columns={
        "points": "points_last_5",
        "goals_for": "goals_for_last_5",
        "goals_against": "goals_against_last_5",
        "shots": "shots_last_5",
        "sot": "sot_last_5"
    })

    return rolling


def main():
    df = pd.read_csv(INPUT_PATH, parse_dates=["date"])

    team_history = build_team_history(df)
    rolling = add_rolling_features(team_history)

    df = df.merge(
        rolling.add_prefix("home_"),
        left_on=["home_team", "date"],
        right_on=["home_team", "home_date"],
        how="left"
    )

    df = df.merge(
        rolling.add_prefix("away_"),
        left_on=["away_team", "date"],
        right_on=["away_team", "away_date"],
        how="left"
    )

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved features to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
