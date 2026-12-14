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

def filter_to_similar_price_trends(result, target_origin, target_dest):

    '''
    For each quarter of our target route, find other trips whose percent change is within some range of the target route's change for that year/quarter
    '''

    years = [2012, 2013]
    quarters = [1, 2, 3, 4]
    passes = []

    result["fare_pct_change"] = np.where(
        (result["Year"] == min(years)) & (result["Quarter"] == 1),
        0,
        result["fare_pct_change"],
    )
    
    for year in years:
        for quarter in quarters:

            target_change_in_price = result[(result["Origin"] == target_origin) & 
                                            (result["Dest"] == target_dest) &
                                            (result["Quarter"] == quarter) &
                                            (result["Year"] == year)]["fare_pct_change"].item()
            
            tolerance = max(8.2, 0.25 * abs(target_change_in_price))

            temp = result[(result["Quarter"] == quarter) &
                              (result["Year"] == year) &
                              (result["fare_pct_change"].between(target_change_in_price - tolerance, target_change_in_price + tolerance))]

            passes.append(temp)

    final = pd.concat(passes, ignore_index=True)
    num_qualifying_quarters = final.groupby(["Origin", "Dest"])["Quarter"].transform("size")
    return final.loc[num_qualifying_quarters == 8].copy()
    

def main():
    target_origin = "ORD"
    target_dest = "PHX"
    summary = build_summary()
    filtered = filter_to_similar_distance(summary, target_origin, target_dest)
    result = compute_q_over_q_price_change(filtered)

    changes = (
        result.pivot(
            index=["Origin", "Dest"],
            columns=["Year", "Quarter"],
            values="fare_pct_change",
        )
        .drop(columns=[(2012, 1)])
    )

    target = changes.loc[(target_origin, target_dest)]
    gaps = changes.drop(index=(target_origin, target_dest)).dropna().sub(target).abs()
    print(gaps.assign(required_tolerance=gaps.max(axis=1))
            .sort_values("required_tolerance")
            .head(15))


    final = filter_to_similar_price_trends(result, target_origin, target_dest)

    final.to_csv(f"data/similar_routes_{target_origin}_to_{target_dest}.csv", index=False)


if __name__ == "__main__":
    main()