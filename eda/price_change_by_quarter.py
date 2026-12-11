import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def calc_avg_ticket_price_ewr_bos(by_airline=False):
    years = [2012, 2013]
    quarters = [1,2,3,4]

    quarterly_summaries = []


    for year in years:
        for quarter in quarters: 
            print(f"Loading: {year}, Q{quarter}")
            df = pd.read_csv(f"data/data_{year}/Origin_and_Destination_Survey_DB1BMarket_{year}_{quarter}.csv")
            
            ewr_bos = df.loc[
                (df["Origin"] == "EWR")
                & (df["Dest"] == "BOS")
                & (df["MktCoupons"] == 1)
                & (df["BulkFare"] != 1)
                & (df["MktFare"] > 0)
                & np.isfinite(df["MktFare"])
                & (df["Passengers"] > 0)
            ].copy()

            ewr_bos["fare_times_passengers"] = ewr_bos["MktFare"] * ewr_bos["Passengers"]

            if by_airline:
                grouped = ewr_bos.groupby(["Year", "Quarter", "TkCarrier", "OpCarrier"]).agg(
                    sampled_passengers=("Passengers", "sum"),
                    total_fare=("fare_times_passengers", "sum"),
                ).reset_index()

            else:
                grouped = ewr_bos.groupby(["Year", "Quarter"]).agg(
                    sampled_passengers=("Passengers", "sum"),
                    total_fare=("fare_times_passengers", "sum"),
                ).reset_index()

            grouped["avg_fare"] = (
                grouped["total_fare"] / grouped["sampled_passengers"]
            ).round(2)

            quarterly_summaries.append(grouped)

    return pd.concat(quarterly_summaries, ignore_index=True)


def plot_avg_price_over_time_no_airline(summary):
    summary = summary.copy()
    summary["period"] = pd.PeriodIndex.from_fields(
        year=summary["Year"], quarter=summary["Quarter"], freq="Q"
    )
    quarters = pd.period_range(
        summary["period"].min(), summary["period"].max(), freq="Q"
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.set_xticks(range(len(quarters)), [f"{q.year} Q{q.quarter}" for q in quarters], rotation=45, ha="right")

    fares = summary.set_index("period")["avg_fare"].reindex(quarters)
    ax.plot(range(len(quarters)), fares, marker="o")

    ax.set_xlabel("Year and quarter")
    ax.set_ylabel("Average fare ($)")
    ax.set_title("EWR --> BOS average fare by quarter")
    fig.tight_layout()
    plt.show()

def plot_avg_price_over_time_by_airline(summary):
    summary = summary.copy()
    summary["period"] = pd.PeriodIndex.from_fields(
        year=summary["Year"], quarter=summary["Quarter"], freq="Q"
    )
    quarters = pd.period_range(
        summary["period"].min(), summary["period"].max(), freq="Q"
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    for (ticketing, operating), group in summary.groupby(["TkCarrier", "OpCarrier"]):
        fares = group.set_index("period")["avg_fare"].reindex(quarters)
        ax.plot(range(len(quarters)), fares, marker="o", label=f"{ticketing} / {operating}")

    ax.set_xticks(range(len(quarters)), [f"{q.year} Q{q.quarter}" for q in quarters],
                  rotation=45, ha="right")

    ax.set_xlabel("Year and quarter")
    ax.set_ylabel("Average fare ($)")
    ax.set_title("EWR --> BOS average fare by quarter")
    ax.legend(title="Ticketing / operating carrier")
    fig.tight_layout()
    plt.show()


def main():
    summary = calc_avg_ticket_price_ewr_bos()
    plot_avg_price_over_time_no_airline(summary)


if __name__ == "__main__":
    main()
