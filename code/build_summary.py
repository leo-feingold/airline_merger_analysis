import numpy as np
import pandas as pd

def build_summary():

    '''
    We want to build one row per route (origin, destination) per quarter. 
    '''

    years = [2012, 2013]
    quarters = [1, 2, 3, 4]

    quarterly_summaries = []

    for year in years:
        for quarter in quarters: 
            print(f"Loading: {year}, Q{quarter}")
            df = pd.read_csv(f"data/data_{year}/Origin_and_Destination_Survey_DB1BMarket_{year}_{quarter}.csv", low_memory=False)

            filtered = df[
                (df["MktCoupons"] == 1) # direct flight
                & (df["BulkFare"] != 1) # no bulk fares
                & (df["MktFare"] > 0) # fare makes sense
                & np.isfinite(df["MktFare"]) # fare makes sense
                & (df["Passengers"] > 0) # num passengers makes sense
                & (df["OriginCountry"] == "US") # domestic
                & (df["DestCountry"] == "US") # domestic
            ].copy()

            filtered["fare_times_passengers"] = filtered["MktFare"] * filtered["Passengers"]

            grouped = filtered.groupby(["Year", "Quarter", "Origin", "Dest"]).agg(
                    sampled_passengers=("Passengers", "sum"),
                    total_fare=("fare_times_passengers", "sum"),
                    distance=("NonStopMiles", "median"),
                    distance_values=("NonStopMiles", "nunique")
                ).reset_index()

            grouped["avg_fare"] = grouped["total_fare"] / grouped["sampled_passengers"]
            quarterly_summaries.append(grouped)

    return pd.concat(quarterly_summaries, ignore_index=True)

def filter_to_similar_distance(summary, target_origin, target_dest):

    '''
    We want to filter our summary df to trips relatively similar to our target trip. Also some other filters...
    '''

    target_dist = summary[(summary["Origin"] == target_origin) & (summary["Dest"] == target_dest)]["distance"].median()
    target_passengers = summary[(summary["Origin"] == target_origin) & (summary["Dest"] == target_dest)]["sampled_passengers"].median()

    filtered = summary[summary["distance"].between(0.75 * target_dist, 1.25 * target_dist)] # filter to trips that are similar in distance
    #filtered = filtered[filtered["sampled_passengers"].between(0.75 * target_passengers, 1.25 * target_passengers)] # filter to trips that are similar in passenger volume 
    filtered = filtered[filtered["sampled_passengers"] >= 1000]
    num_qualifying_quarters = filtered.groupby(["Origin", "Dest"])["Quarter"].transform("size")

    return filtered.loc[num_qualifying_quarters == 8].copy()
    
def compute_q_over_q_price_change(filtered):
    '''
    Compute the quarter over quarter price percent change
    '''

    result = filtered.sort_values(["Origin", "Dest", "Year", "Quarter"], ascending=[True, True, True, True])
    result["previous_fare"] = result.groupby(["Origin", "Dest"])["avg_fare"].shift(1)

    result["fare_change"] = result["avg_fare"] - result["previous_fare"]
    result["fare_pct_change"] = 100 * result["fare_change"] / result["previous_fare"]

    return result

def main():
    summary = build_summary()
    filtered = filter_to_similar_distance(summary, "EWR", "MSP")
    result = compute_q_over_q_price_change(filtered)

    result.to_csv("data/summary.csv", index=False)


if __name__ == "__main__":
    main()