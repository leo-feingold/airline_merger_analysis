import pandas as pd

from find_similar_routes.find_similar_routes import (
    load_route_summary,
    filter_eligible_routes,
    calculate_quarterly_fare_changes,
    match_routes_by_fare_trend,
)


def load_data():
    treated_routes = pd.read_csv("data/treated_routes.csv")
    route_summary = load_route_summary()

    return treated_routes, route_summary


def find_most_similar(treated_routes, route_summary):

    results = []

    routes = treated_routes[["Origin", "Dest"]].drop_duplicates()

    for origin, dest in routes.itertuples(index=False):

        print(f"Finding matches for {origin} -> {dest}")

        filtered = filter_eligible_routes(route_summary, origin, dest)

        if not ((filtered["Origin"] == origin) & (filtered["Dest"] == dest)).any():
            print(f"Skipping {origin} -> {dest}")
            continue

        changes = calculate_quarterly_fare_changes(filtered)

        final = match_routes_by_fare_trend(changes, origin, dest, k=5)

        final["treated_origin"] = origin
        final["treated_dest"] = dest

        final["is_target"] = (
            (final["Origin"] == origin) &
            (final["Dest"] == dest)
        ).astype(int)

        results.append(final)

    if not results:
        raise ValueError("No treated routes survived filtering.")

    return pd.concat(results, ignore_index=True)


def main():
    treated_routes, route_summary = load_data()

    results = find_most_similar(treated_routes, route_summary)

    results.to_csv("data/matched_routes.csv", index=False)


if __name__ == "__main__":
    main()