"""Plot 2013 validation errors grouped by 2010–2012 training RMSE."""
import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from match_routes import OUTPUT

ROUTE = ["treated_origin", "treated_dest"]
BINS = [0, 3.32, 5, 7.5, 10, np.inf]
LABELS = ["[0, 3.32)", "[3.32, 5)", "[5, 7.5)", "[7.5, 10)", "10+"]


def summarize(pairs):
    valid = pairs.dropna(subset=["train_rmse", "validation_rmse"]).copy()
    if valid.empty:
        raise ValueError("No complete pairs for this selection. Check pairs.csv.")

    valid["group"] = pd.cut(valid.train_rmse, BINS, labels=LABELS, right=False)
    # Compare each pair with the median control for the same treated route.
    baseline = valid.groupby(ROUTE).validation_rmse.transform("median")
    valid["difference"] = valid.validation_rmse - baseline

    rows, values = [], []
    for label in LABELS:
        group = valid.loc[valid["group"] == label]
        errors = group.validation_rmse
        values.append(errors.to_numpy())
        # Give each represented treated route equal weight in this comparison.
        by_route = group.groupby(ROUTE).difference.mean()
        rows.append({
            "training_rmse": label,
            "pairs": len(group),
            "treated_routes": len(by_route),
            "mean_2013": errors.mean(),
            "median_2013": errors.median(),
            "vs_route_median": by_route.mean(),
        })
    return pd.DataFrame(rows), values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", nargs="*", help="Optional treated airports, e.g. BNA DCA")
    args = parser.parse_args()
    pairs = pd.read_csv(OUTPUT / "pairs.csv")
    title, suffix = "All treated routes", ""
    if args.route:
        if len(args.route) != 2:
            parser.error("Provide both airports, e.g. BNA DCA")
        origin, dest = [code.upper() for code in args.route]
        pairs = pairs.loc[(pairs.treated_origin == origin) & (pairs.treated_dest == dest)]
        title, suffix = f"{origin} → {dest}", f"_{origin}_{dest}"

    summary, values = summarize(pairs)
    print(summary.round(2).to_string(index=False))
    print("Negative vs_route_median means lower error than the typical control for the same route.")
    print(f"Excluded {len(pairs) - summary.pairs.sum()} incomplete pairs.")
    summary.to_csv(OUTPUT / f"validation_groups{suffix}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
    ticks = []
    for i, row in enumerate(summary.itertuples(), start=1):
        ticks.append(f"{row.training_rmse}\\n{row.pairs} pairs\\n{row.treated_routes} treated routes")
        if row.pairs == 0:
            ax.text(i, 0.08, "No pairs", transform=ax.get_xaxis_transform(),
                    ha="center", color="gray")
            continue
        ax.boxplot(values[i-1], positions=[i], widths=0.55, patch_artist=True,
                   manage_ticks=False, boxprops=dict(facecolor="#9bc8de"),
                   medianprops=dict(color="#143954", linewidth=2.5),
                   flierprops=dict(markersize=3, alpha=0.45))
    ax.set_xticks(range(1, 6))
    ax.set_xticklabels(ticks)
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(bottom=0)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.25)
    ax.set_title(f"{title}  |  2013 fare-change errors by historical match quality", pad=14)
    ax.set_ylabel("2013 validation RMSE (percentage points)")
    ax.set_xlabel("2010–2012 training RMSE (percentage points)", labelpad=12)
    fig.savefig(OUTPUT / f"validation_groups{suffix}.png", dpi=180)
    plt.show()


if __name__ == "__main__":
    main()
