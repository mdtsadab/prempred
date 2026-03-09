import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

DATA_PATH = "backend/data/features/matches_features.csv"

def main():
    df = pd.read_csv(DATA_PATH)

    # Define target
    def outcome(row):
        if row["home_goals"] > row["away_goals"]:
            return 0  # home win
        elif row["home_goals"] < row["away_goals"]:
            return 2  # away win
        else:
            return 1  # draw

    df["result"] = df.apply(outcome, axis=1)

    feature_cols = [
        "home_points_last_5",
        "away_points_last_5",
        "home_goals_for_last_5",
        "away_goals_for_last_5",
        "home_goals_against_last_5",
        "away_goals_against_last_5",
        "home_shots_last_5",
        "away_shots_last_5",
        "home_sot_last_5",
        "away_sot_last_5"
    ]

    df_model = df.dropna(subset=feature_cols + ["result"])

    X = df_model[feature_cols]
    y = df_model["result"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))

if __name__ == "__main__":
    main()
