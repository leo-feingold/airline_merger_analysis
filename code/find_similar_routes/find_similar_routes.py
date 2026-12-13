import numpy as np
import pandas as pd


def load_route_summary():

    '''
    load the quarterly route summary created by build_route_summary.py
    '''

    return pd.read_csv("data/route_summary.csv")


def filter_eligible_routes(summary, target_origin, target_dest):
    '''
    keep routes within 25% of the target distance with 1,000+ sampled passengers each quarter
    '''

    target = summary[(summary["Origin"] == target_origin) & (summary["Dest"] == target_dest)]
    target_dist = target["distance"].median()

    filtered = summary[summary["distance"].between(0.75 * target_dist, 1.25 * target_dist)]
    filtered = filtered[filtered["sampled_passengers"] >= 1000]
    num_qualifying_quarters = filtered.groupby(["Origin", "Dest"])["Quarter"].transform("size")

    return filtered.loc[num_qualifying_quarters == 8].copy()


def calculate_quarterly_fare_changes(filtered):

    '''
    calculate each route's dollar and percentage fare changes from the previous quarter
    '''

    result = filtered.sort_values(["Origin", "Dest", "Year", "Quarter"])
    result["previous_fare"] = result.groupby(["Origin", "Dest"])["avg_fare"].shift(1)

    result["fare_change"] = result["avg_fare"] - result["previous_fare"]
    result["fare_pct_change"] = 100 * result["fare_change"] / result["previous_fare"]

    return result


def match_routes_by_fare_trend(result, target_origin, target_dest, k=5):

    '''
    return quarterly observations for the target and its k closest fare trends
    '''

    vectors = result.pivot(
        index=["Origin", "Dest"],
        columns=["Year", "Quarter"],
        values="fare_pct_change"
    ).sort_index(axis=1)

    vectors = vectors.iloc[:, 1:].dropna()
    target_vector = vectors.loc[(target_origin, target_dest)].to_numpy()

    distances = np.linalg.norm(vectors.to_numpy() - target_vector, axis=1)
    route_distances = pd.Series(distances, index=vectors.index, name="euclidean_distance")
    route_distances = route_distances.drop(index=(target_origin, target_dest))
    route_distances = route_distances.drop(index=(target_dest, target_origin))
    closest_routes = route_distances.nsmallest(k).reset_index()

    target = pd.DataFrame({
        "Origin": [target_origin],
        "Dest": [target_dest],
        "euclidean_distance": [0.0]
    })

    selected_routes = pd.concat([target, closest_routes], ignore_index=True)
    final = result.merge(selected_routes, on=["Origin", "Dest"], how="inner")

    return final.sort_values(["euclidean_distance", "Year", "Quarter"])


def main():
    target_origin = "LGA"
    target_dest = "CMH"
    k = 5

    summary = load_route_summary()
    filtered = filter_eligible_routes(summary, target_origin, target_dest)
    result = calculate_quarterly_fare_changes(filtered)
    final = match_routes_by_fare_trend(result, target_origin, target_dest, k)

    final.to_csv(f"data/similar_routes_{target_origin}_to_{target_dest}.csv", index=False)


if __name__ == "__main__":
    main()

