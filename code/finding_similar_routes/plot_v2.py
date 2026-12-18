import pandas as pd
import matplotlib.pyplot as plt


def main():

    treated_origin = "ORD"
    treated_dest = "PHL"

    control_origin = "ABQ"
    control_dest = "DAL"

    df = pd.read_csv(
        "/Users/leofeingold/Desktop/airline_merger_analysis/data/route_summary_2010_through_2013.csv"
    )

    # Filter to the two desired routes
    df = df.loc[
        ((df["Origin"] == treated_origin) & (df["Dest"] == treated_dest))
        |
        ((df["Origin"] == control_origin) & (df["Dest"] == control_dest))
    ].copy()

    df = df.sort_values(["Year", "Quarter"])

    df["period"] = df["Year"].astype(str) + " Q" + df["Quarter"].astype(str)

    treated = df.loc[
        (df["Origin"] == treated_origin) & (df["Dest"] == treated_dest)
    ]

    control = df.loc[
        (df["Origin"] == control_origin) & (df["Dest"] == control_dest)
    ]

    # Plot average fares
    plt.figure(figsize=(12, 6))

    plt.plot(
        treated["period"], treated["avg_fare"],
        label=f"{treated_origin} → {treated_dest} (Treated)",
        color="black", linewidth=2.5, marker="o"
    )

    plt.plot(
        control["period"], control["avg_fare"],
        label=f"{control_origin} → {control_dest} (Control)",
        color="steelblue", linewidth=2, marker="o"
    )

    plt.axvline(
        x="2013 Q1",
        color="red",
        linestyle="--",
        label="Beginning of Validation Period"
    )

    plt.xlabel("Quarter")
    plt.ylabel("Average Ticket Price ($)")
    plt.title("Average Quarterly Ticket Prices (2010–2013)")
    plt.xticks(rotation=45)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()