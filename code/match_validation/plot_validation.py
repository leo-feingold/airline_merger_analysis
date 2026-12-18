"""Run after match_routes.py. Optionally specify a treated route, e.g. BNA DCA."""
import argparse

import matplotlib.pyplot as plt
import pandas as pd

from match_routes import OUTPUT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", nargs="*", help="Treated origin and destination")
    args = parser.parse_args()
    pairs = pd.read_csv(OUTPUT / "pairs.csv")
    title = "All treated routes"
    if args.route:
        if len(args.route) != 2:
            parser.error("Provide both airports, e.g. BNA DCA")
        origin, dest = [code.upper() for code in args.route]
        pairs = pairs.loc[(pairs.treated_origin == origin) & (pairs.treated_dest == dest)]
        title = f"{origin} → {dest}"

    valid = pairs.dropna(subset=["train_rmse", "validation_rmse"])
    if valid.empty:
        parser.error("No complete pairs for this selection. Check pairs.csv.")

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(valid.train_rmse, valid.validation_rmse, s=20, alpha=0.45, edgecolors="none")
    ax.set(xlabel="2010–2012 training RMSE (percentage points)",
           ylabel="2013 validation RMSE (percentage points)",
           title=f"{title}  |  Quarterly fare changes  |  {len(valid):,} complete pairs")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    suffix = f"_{origin}_{dest}" if args.route else ""
    fig.savefig(OUTPUT / f"validation{suffix}.png", dpi=180)
    plt.show()


if __name__ == "__main__":
    main()
