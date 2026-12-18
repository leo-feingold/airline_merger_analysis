import pandas as pd
import numpy as np

route_quarter = ["Year", "Quarter", "Origin", "Dest"]


def load_quarter(year, quarter):

    '''
    Load raw DB1B market data for a given quarter
    '''

    return pd.read_csv(f"data/data_{year}/Origin_and_Destination_Survey_DB1BMarket_{year}_{quarter}.csv", low_memory=False)


def filter_tickets(df):

    '''
    Keep valid domestic, direct, non bulk tickets
    '''

    return df.loc[
        (df["MktCoupons"] == 1)
        & (df["BulkFare"] != 1)
        & (df["MktFare"] > 0)
        & np.isfinite(df["MktFare"])
        & (df["Passengers"] > 0)
        & (df["OriginCountry"] == "US")
        & (df["DestCountry"] == "US")
    ].copy()


def aggregate_carrier_data(df):

    '''
    Calculate total passengers and revenue by carrier, route, and quarter
    '''

    df["revenue"] = df["MktFare"] * df["Passengers"]

    return (
        df.groupby(route_quarter + ["TkCarrier"])
        .agg(
            sampled_passengers=("Passengers", "sum"),
            total_revenue=("revenue", "sum")
        )
        .reset_index()
    )


def calculate_market_shares(df):
    
    '''
    Calculate revenue and passenger market shares
    '''

    routes = df.groupby(route_quarter)

    df["route_revenue"] = routes["total_revenue"].transform("sum")
    df["route_passengers"] = routes["sampled_passengers"].transform("sum")

    df["revenue_share"] = df["total_revenue"] / df["route_revenue"]
    df["passenger_share"] = df["sampled_passengers"] / df["route_passengers"]

    return df


def main():

    years = [2010, 2011, 2012, 2013]
    quarters = [1, 2, 3, 4]

    quarterly_data = []

    for year in years:
        for quarter in quarters:

            print(f"Processing {year} Q{quarter}")

            df = load_quarter(year, quarter)
            df = filter_tickets(df)
            df = aggregate_carrier_data(df)
            df = calculate_market_shares(df)

            quarterly_data.append(df)

    market_shares = pd.concat(quarterly_data, ignore_index=True)

    market_shares.to_csv("data/market_shares_2010_through_2013.csv", index=False)


if __name__ == "__main__":
    main()