import matplotlib.pyplot as plt
import pandas as pd


def main():
    df = pd.read_csv("data/summary.csv")

    fares = df.pivot(
        index=["Year", "Quarter"],
        columns=["Origin", "Dest"],
        values="avg_fare",
    ).sort_index()

    x = range(len(fares))
    labels = [f"{year} Q{quarter}" for year, quarter in fares.index]

    fig, ax = plt.subplots(figsize=(9, 5))

    for origin, dest in fares.columns:
        is_target = (origin, dest) == ("EWR", "MSP")
        ax.plot(
            x,
            fares[(origin, dest)],
            marker="o",
            linewidth=3 if is_target else 1.5,
            label=f"{origin} → {dest}",
        )

    ax.set_xticks(x, labels)
    ax.set_xlabel("Year and quarter")
    ax.set_ylabel("Average fare ($)")
    ax.set_title("Quarterly average fares by route")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()

    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()