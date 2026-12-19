import numpy as np
import pandas as pd


def build_route_summary():
    '''
    calculate passenger totals, distance and passenger-weighted fares by route-quarter
    '''

    years = [2010, 2011, 2012, 2013]
    quarters = [1, 2, 3, 4]
    quarterly_summaries = []

    for year in years:
        for quarter in quarters:
            print(f"Loading: {year}, Q{quarter}")
            df = pd.read_csv(f"data/data_{year}/Origin_and_Destination_Survey_DB1BMarket_{year}_{quarter}.csv",low_memory=False)

            filtered = df[
                (df["MktCoupons"] == 1)
                & (df["BulkFare"] != 1)
                & (df["MktFare"] > 0)
                & np.isfinite(df["MktFare"])
                & (df["Passengers"] > 0)
                & (df["OriginCountry"] == "US")
                & (df["DestCountry"] == "US")
            ].copy()

            filtered["fare_times_passengers"] = filtered["MktFare"] * filtered["Passengers"]

            grouped = filtered.groupby(["Year", "Quarter", "Origin", "Dest", "OriginCityMarketID", "DestCityMarketID"]).agg(
                sampled_passengers=("Passengers", "sum"),
                total_fare=("fare_times_passengers", "sum"),
                distance=("NonStopMiles", "median"),
                distance_values=("NonStopMiles", "nunique")
            ).reset_index()

            grouped["avg_fare"] = grouped["total_fare"] / grouped["sampled_passengers"]
            quarterly_summaries.append(grouped)

    return pd.concat(quarterly_summaries, ignore_index=True)


def main():
    summary = build_route_summary()
    summary.to_csv("data/route_summary_2010_through_2013_with_cities.csv", index=False)


if __name__ == "__main__":
    main()

