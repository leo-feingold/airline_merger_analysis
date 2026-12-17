import pandas as pd
import matplotlib.pyplot as plt


def main():
    target_origin = "ORD"
    target_dest = "PHL"
    percent_mode = False

    path = f"data/similar_routes_2010_through_2012/similar_routes_{target_origin}_to_{target_dest}.csv"
    df = pd.read_csv(path)
    df = df.sort_values(["euclidean_distance", "Year", "Quarter"])
    df = df.iloc[0:24]

    if percent_mode:
        column = "fare_pct_change"
        ylabel = "Fare change from previous quarter (%)"
        title = "Quarterly fare changes"
    else:
        column = "avg_fare"
        ylabel = "Average fare ($)"
        title = "Average quarterly fares"

    df = df.dropna(subset=[column])

    plt.figure(figsize=(12, 6))

    for i, ((origin, dest), route) in enumerate(df.groupby(["Origin", "Dest"], sort=False)):
        quarters = route["Year"].astype(str) + " Q" + route["Quarter"].astype(str)
        distance = route["euclidean_distance"].iloc[0]

        if (origin, dest) == (target_origin, target_dest):
            label = f"{origin} --> {dest} (Target Route)"
            plt.plot(quarters, route[column], "ko-", linewidth=3, label=label, zorder=100)
        else:
            label = f"{origin} --> {dest} ({distance:.2f})"
            plt.plot(quarters, route[column], "o-", label=label, zorder=99-i, alpha=max(0.3, 1 - 0.12 * i))

    plt.title(f"{title} for {target_origin} --> {target_dest} and similar routes")
    plt.ylabel(ylabel)

    if percent_mode:
        plt.axhline(0, color="gray", linewidth=0.8)

    plt.legend(title="Route (Euclidean distance)")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()