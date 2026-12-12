import pandas as pd
import numpy as np


def load_data():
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

            grouped = filtered.groupby(["Year", "Quarter", "Origin", "Dest", "TkCarrier"]).agg(
                    sampled_passengers=("Passengers", "sum"),
                    total_fare=("fare_times_passengers", "sum"),
                ).reset_index()

            quarterly_summaries.append(grouped)

    return pd.concat(quarterly_summaries, ignore_index=True)

def find_airlines_operating_on_route(data):

    data["route_total_fare"] = data.groupby(["Origin", "Dest", "Year", "Quarter"])["total_fare"].transform("sum")
    data["route_total_passengers"] = data.groupby(["Origin", "Dest", "Year", "Quarter"])["sampled_passengers"].transform("sum")

    data["fare_share_on_route"] = data["total_fare"] / data["route_total_fare"]
    data["passenger_share_on_route"] = (data["sampled_passengers"] / data["route_total_passengers"])

    return data


def quick_load():
    df = pd.read_csv("/Users/leofeingold/Desktop/airline_merger_analysis/data/airlines_on_routes.csv") 
    return df

def route_lookup(df, target_origin = "EWR", target_dest = "MSP"):
    airlines_on_route = df[(df["Origin"] == target_origin) & (df["Dest"] == target_dest)]
    query = airlines_on_route.loc[(airlines_on_route["Quarter"] == 1) & (airlines_on_route["Year"] == 2012)]

    print(query[['TkCarrier','fare_share_on_route', 'passenger_share_on_route']])

def find_merger_affected_routes(df):

    route_quarter = ["Year", "Quarter", "Origin", "Dest"]

    carrier_counts = (
        df.loc[df["TkCarrier"].isin(["AA", "US"])]
        .groupby(route_quarter)["TkCarrier"]
        .nunique()
    )
    
    return carrier_counts[carrier_counts.eq(2)].reset_index()[route_quarter]


def main():
    #data = load_data()
    #result = find_airlines_operating_on_route(data)
    #result.to_csv("data/airlines_on_routes.csv", index=False)
    
    df = quick_load()
    route_lookup(df, target_origin = "BOS", target_dest = "MIA")
    #affected_routes = find_merger_affected_routes(df)
    #affected_routes.to_csv("data/affected_routes.csv")

if __name__ == "__main__":
    main()