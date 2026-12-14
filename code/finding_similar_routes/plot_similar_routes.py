import pandas as pd
import matplotlib.pyplot as plt


def plot_best_match():

    df = pd.read_csv("data/matched_routes.csv")
    non_treated = pd.read_csv("data/non_treated_routes.csv")

    # Get unique non-treated routes
    non_treated = non_treated[["Origin", "Dest"]].drop_duplicates()

    # Exclude target routes
    matches = df[df["euclidean_distance"] > 0]

    # Only consider matches that are non-treated
    matches = matches.merge(
        non_treated,
        on=["Origin", "Dest"],
        how="inner"
    )

    if matches.empty:
        raise ValueError("No non-treated matches found.")

    # Find the best eligible match
    best_match_dist = matches["euclidean_distance"].min()
    best_match_df = matches[matches["euclidean_distance"] == best_match_dist]

    # Control route
    best_match_origin = best_match_df["Origin"].iloc[0]
    best_match_dest = best_match_df["Dest"].iloc[0]

    # Treated route
    original_origin = best_match_df["treated_origin"].iloc[0]
    original_dest = best_match_df["treated_dest"].iloc[0]

    # Filter to the relevant matching group
    df = df[
        (df["treated_origin"] == original_origin)
        & (df["treated_dest"] == original_dest)
    ]

    # Keep only the treated route and its best non-treated match
    df = df[
        (df["is_target"] == 1)
        | (
            (df["Origin"] == best_match_origin)
            & (df["Dest"] == best_match_dest)
        )
    ]

    fares = df.pivot(
        index=["Year", "Quarter"],
        columns=["Origin", "Dest"],
        values="avg_fare",
    ).sort_index()

    x = range(len(fares))
    labels = [f"{year} Q{quarter}" for year, quarter in fares.index]

    fig, ax = plt.subplots(figsize=(9, 5))

    for origin, dest in fares.columns:
        is_target = (origin, dest) == (original_origin, original_dest)

        ax.plot(
            x,
            fares[(origin, dest)],
            marker="o",
            linewidth=3 if is_target else 1.5,
            label=f"{origin} --> {dest} ({'Treated' if is_target else 'Control'})",
        )

    ax.set_xticks(x, labels)
    ax.set_xlabel("Year and quarter")
    ax.set_ylabel("Average fare ($)")
    ax.set_title(
        f"Quarterly average fares by route\n"
        f"Euclidean Distance: {best_match_dist:.2f}"
    )
    ax.grid(axis="y", alpha=0.25)
    ax.legend()

    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_best_match()