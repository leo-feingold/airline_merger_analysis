"""Run this script to score every eligible pair using the existing CSVs."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"
OUTPUT = DATA / "match_validation"
ROUTE = ["Origin", "Dest"]
PERIODS = pd.MultiIndex.from_product(
    [range(2010, 2014), range(1, 5)], names=["Year", "Quarter"]
)


def score_pairs(summary, treated, controls):
    # Reindex before computing changes so a missing quarter never gets skipped.
    fares = summary.pivot(index=ROUTE, columns=["Year", "Quarter"], values="avg_fare")
    fares = fares.reindex(columns=PERIODS)
    fares = fares.where(np.isfinite(fares) & (fares > 0))
    changes = fares.pct_change(axis=1, fill_method=None).mul(100)

    train = summary.loc[summary["Year"].between(2010, 2012)]
    candidates = train.merge(controls[ROUTE].drop_duplicates(), on=ROUTE)
    candidates = candidates.loc[candidates["sampled_passengers"] >= 1000]
    distances = train.groupby(ROUTE)["distance"].median()
    results = []

    for target in treated[ROUTE].drop_duplicates().itertuples(index=False, name=None):
        if target not in fares.index or fares.loc[target, :].iloc[:12].isna().any():
            print(f"Skipping {target} due to incomplete training fares")
            continue

        miles = distances.loc[target]
        nearby = candidates.loc[candidates["distance"].between(0.75 * miles, 1.25 * miles)]
        counts = nearby.groupby(ROUTE).size()
        eligible = counts[counts == 12].index
        eligible = eligible.drop([target, target[::-1]], errors="ignore")

        # The first change is 2010 Q2. Change 12 compares 2013 Q1 with 2012 Q4.
        gaps = changes.loc[eligible].sub(changes.loc[target, :], axis="columns")
        training = gaps.iloc[:, 1:12].dropna()
        validation = gaps.loc[training.index].iloc[:, 12:16]
        if training.empty:
            print(f"No eligible controls for {target}")
            continue

        pairs = training.index.to_frame(index=False)
        pairs.columns = ["control_origin", "control_dest"]
        pairs.insert(0, "treated_origin", target[0])
        pairs.insert(1, "treated_dest", target[1])
        pairs["validation_changes"] = validation.count(axis=1).to_numpy()

        # Missing validation changes leave both validation scores blank.
        for name, errors in [("train", training), ("validation", validation)]:
            distance = np.linalg.norm(errors.to_numpy(), axis=1)
            pairs[f"{name}_euclidean"] = distance
            pairs[f"{name}_rmse"] = distance / np.sqrt(errors.shape[1])

        results.append(pairs.sort_values("train_rmse"))

    if not results:
        raise ValueError("No eligible pairs. Check training coverage and route lists.")
    return pd.concat(results, ignore_index=True)


def main():
    summary = pd.read_csv(DATA / "route_summary_2010_through_2013.csv")
    summary = summary.loc[summary["Year"].between(2010, 2013) & summary["Quarter"].between(1, 4)]
    treated = pd.read_csv(DATA / "treated_routes_2010_through_2012.csv")
    controls = pd.read_csv(DATA / "control_routes_2010_through_2012.csv")
    pairs = score_pairs(summary, treated, controls)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(OUTPUT / "pairs.csv", index=False)
    print(f"Saved {len(pairs)} pairs to {OUTPUT / 'pairs.csv'}")
    print(f"Pairs with all four validation changes: {pairs['validation_rmse'].count()}")


if __name__ == "__main__":
    main()
