import pandas as pd

RAW_PATH = "backend/data/raw/PremierLeague.csv"
OUT_PATH = "backend/data/processed/matches_clean.csv"


def main():
    df = pd.read_csv(RAW_PATH)

    df_clean = df[[
        "MatchID",
        "Season",
        "MatchWeek",
        "Date",
        "HomeTeam",
        "AwayTeam",
        "FullTimeHomeTeamGoals",
        "FullTimeAwayTeamGoals",
        "HomeTeamPoints",
        "AwayTeamPoints",
        "HomeTeamShots",
        "AwayTeamShots",
        "HomeTeamShotsOnTarget",
        "AwayTeamShotsOnTarget"
    ]].copy()

    df_clean.columns = [
        "match_id",
        "season",
        "matchweek",
        "date",
        "home_team",
        "away_team",
        "home_goals",
        "away_goals",
        "home_points",
        "away_points",
        "home_shots",
        "away_shots",
        "home_sot",
        "away_sot"
    ]

    df_clean["date"] = pd.to_datetime(df_clean["date"])

    df_clean.to_csv(OUT_PATH, index=False)
    print(f"Saved {len(df_clean)} matches to {OUT_PATH}")

if __name__ == "__main__":
    main()
