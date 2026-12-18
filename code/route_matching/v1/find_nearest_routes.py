import numpy as np
import pandas as pd


def load_data():

    '''
    Load quarterly route summaries, treated routes, and control routes
    '''

    summary = pd.read_csv("data/route_summary_2010_through_2013.csv")
    summary = summary[summary["Year"] < 2013]
    treated = pd.read_csv("data/treated_routes_2010_through_2012.csv")
    controls = pd.read_csv("data/control_routes_2010_through_2012.csv")

    return summary, treated, controls

def filter_eligible_routes(summary, controls, target_origin, target_dest):

    '''
    Keep control routes within 25% of the target distance with >= 1000 sampled passengers each quarter
    '''

    target = summary.loc[(summary["Origin"] == target_origin) & (summary["Dest"] == target_dest)].copy()

    target_dist = target["distance"].median()

    control_summary = summary.merge(
        controls[["Origin", "Dest"]],
        on=["Origin", "Dest"],
        how="inner"
    )

    filtered = control_summary.loc[
        (control_summary["distance"].between(0.75 * target_dist, 1.25 * target_dist)) & 
        (control_summary["sampled_passengers"] >= 1000)
    ]

    num_qualifying_quarters = filtered.groupby(["Origin", "Dest"])["Quarter"].transform("size")

    eligible = filtered.loc[num_qualifying_quarters == 12].copy()

    return pd.concat([target, eligible], ignore_index=True)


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

    if (target_origin, target_dest) not in vectors.index:
        return None

    target_vector = vectors.loc[(target_origin, target_dest)].to_numpy()

    distances = np.linalg.norm(vectors.to_numpy() - target_vector, axis=1)
    route_distances = pd.Series(distances, index=vectors.index, name="euclidean_distance")
    
    route_distances = route_distances.drop(index=[
        (target_origin, target_dest),
        (target_dest, target_origin)
        ],
        errors="ignore"
    )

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

    k = 5

    summary, treated, controls = load_data()

    for i in range(len(treated)):
        target_origin = treated.iloc[i]["Origin"]
        target_dest = treated.iloc[i]["Dest"]

        print(f"Finding matches for {target_origin} -> {target_dest}")

        filtered = filter_eligible_routes(summary, controls, target_origin, target_dest)

        result = calculate_quarterly_fare_changes(filtered)

        final = match_routes_by_fare_trend(result, target_origin, target_dest, k)

        if final is None:
            print(f"Skipping {target_origin} -> {target_dest}")
            continue

        print(final[["Origin", "Dest", "euclidean_distance"]].drop_duplicates())

        final.to_csv(f"data/similar_routes_2010_through_2012/similar_routes_{target_origin}_to_{target_dest}.csv", index=False)


if __name__ == "__main__":
    main()

