import pandas as pd
import numpy as np


def load_data():
    route_summary = pd.read_csv("data/route_summary_2010_through_2013_with_cities.csv")
    route_summary = route_summary.loc[route_summary["Year"].between(2010, 2013)]

    treated_routes = pd.read_csv("data/treated_routes_2010_through_2012.csv")
    control_routes = pd.read_csv("data/control_routes_2010_through_2012.csv")

    return route_summary, treated_routes, control_routes

def calculate_quarterly_fare_changes(route_summary):

    route_summary = route_summary.sort_values(["Origin", "Dest", "Year", "Quarter"])
    route_summary["previous_fare"] = route_summary.groupby(["Origin", "Dest"])["avg_fare"].shift(1)

    route_summary["fare_change"] = route_summary["avg_fare"] - route_summary["previous_fare"]
    route_summary["fare_pct_change"] = 100 * route_summary["fare_change"] / route_summary["previous_fare"]

    return route_summary

def filter_eligible_routes(route_summary, control_routes, target_origin, target_dest):

    training = route_summary.loc[route_summary["Year"].between(2010, 2012)]

    target = route_summary.loc[
        (route_summary["Origin"] == target_origin) &
        (route_summary["Dest"] == target_dest)
    ].copy()

    target_dist = target.loc[target["Year"].between(2010, 2012), "distance"].median()

    control_summary = training.merge(
        control_routes[["Origin", "Dest"]],
        on=["Origin", "Dest"],
        how="inner"
    )

    target_origin_city = target["OriginCityMarketID"].iloc[0]
    target_dest_city = target["DestCityMarketID"].iloc[0]

    same_direction = (
        (control_summary["OriginCityMarketID"] == target_origin_city) &
        (control_summary["DestCityMarketID"] == target_dest_city)
    )

    reverse_direction = (
        (control_summary["OriginCityMarketID"] == target_dest_city) &
        (control_summary["DestCityMarketID"] == target_origin_city)
    )

    # Do we want to include reverse directions? Spillover effect? 
    """
    filtered = control_summary.loc[
        ~(same_direction | reverse_direction) &
        (control_summary["distance"].between(0.75 * target_dist, 1.25 * target_dist)) & 
        (control_summary["sampled_passengers"] >= 1000)
    ]
    """

    filtered = control_summary.loc[
        ~(same_direction) &
        (control_summary["distance"].between(0.75 * target_dist, 1.25 * target_dist)) & 
        (control_summary["sampled_passengers"] >= 1000)
    ]

    num_qualifying_quarters = filtered.groupby(["Origin", "Dest"])["Quarter"].transform("size")

    eligible_routes = filtered.loc[
        num_qualifying_quarters == 12, ["Origin", "Dest"]
    ].drop_duplicates()

    eligible = route_summary.merge(
        eligible_routes,
        on=["Origin", "Dest"],
        how="inner"
    )

    target["is_target"] = True
    eligible["is_target"] = False

    return pd.concat([target, eligible], ignore_index=True)

def calculate_rmse(target_changes, control_changes):

    diff = target_changes - control_changes
    rmse = np.sqrt(np.mean(diff**2))

    return rmse

def score_pairs(eligible):

    target = eligible.loc[eligible["is_target"]]
    target = target.sort_values(["Year", "Quarter"])
    target_train = target.loc[target["Year"] < 2013]
    target_validation = target.loc[target["Year"] == 2013]
    target_train_vector = target_train["fare_pct_change"].to_numpy()[1:]
    target_validation_vector = target_validation["fare_pct_change"].to_numpy()

    controls = eligible.loc[~eligible["is_target"]]
    scores = []

    for (origin, dest), group in controls.groupby(["Origin", "Dest"]):

        group = group.sort_values(["Year", "Quarter"])

        control_train = group.loc[group["Year"] < 2013]
        control_validation = group.loc[group["Year"] == 2013]

        control_train_vector = control_train["fare_pct_change"].to_numpy()[1:]
        control_validation_vector = control_validation["fare_pct_change"].to_numpy()

        training_score = calculate_rmse(target_train_vector, control_train_vector)
        validation_score = calculate_rmse(target_validation_vector, control_validation_vector)

        scores.append({
            "treated_origin": target["Origin"].iloc[0],
            "treated_dest": target["Dest"].iloc[0],
            "control_origin": origin,
            "control_dest": dest,
            "train_rmse": training_score,
            "validation_rmse": validation_score
        })

    return pd.DataFrame(scores)

def main():

    route_summary, treated_routes, control_routes = load_data()

    route_summary = calculate_quarterly_fare_changes(route_summary)

    results = []

    for _, row in treated_routes.iterrows():

        target_origin = row["Origin"]
        target_dest = row["Dest"]

        eligible = filter_eligible_routes(route_summary, control_routes, target_origin, target_dest)

        pairs = score_pairs(eligible)

        results.append(pairs)

    final_results = pd.concat(results, ignore_index=True)
    final_results.to_csv("data/pairs_v3.csv", index=False)

    print(final_results.shape)
    print(final_results.head(10))
    print(final_results.isna().sum())


if __name__ == "__main__":
    main()
