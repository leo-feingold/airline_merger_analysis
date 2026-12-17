import pandas as pd

route_quarter = ["Year", "Quarter", "Origin", "Dest"]


def load_market_shares():

    '''
    Load previously calculated airline market shares
    '''

    df = pd.read_csv("data/market_shares_2010_through_2013.csv")
    df = df[df["Year"] < 2013].copy()

    return df


def get_merging_carrier_shares(df):

    '''
    Get American and US Airways revenue shares for each route-quarter
    '''

    merging_carriers = df.loc[df["TkCarrier"].isin(["AA", "US"])]

    shares = merging_carriers.pivot(
        index=route_quarter,
        columns="TkCarrier",
        values="revenue_share"
    )

    shares = shares.reindex(columns=["AA", "US"]).fillna(0)

    return shares.reset_index()


def identify_treated_routes(df, min_share, min_quarters=8):

    '''
    Identify routes where both carriers meet the min market-share threshold for at least n out of k quarters
    '''

    qualifying = df.loc[
        (df["AA"] >= min_share)
        & (df["US"] >= min_share)
    ].copy()

    counts = qualifying.groupby(["Origin", "Dest"]).size()

    treated = counts[counts >= min_quarters].reset_index(name="qualifying_quarters")
    treated = treated.drop("qualifying_quarters", axis=1)

    return treated



def main():

    min_share = 0.15
    min_quarters = 10

    market_shares = load_market_shares()

    carrier_shares = get_merging_carrier_shares(market_shares)

    treated_routes = identify_treated_routes(carrier_shares, min_share, min_quarters)

    print(treated_routes.head(20))
    print(f"Qualifying Routes: {len(treated_routes)}")

    treated_routes.to_csv("data/treated_routes_2010_through_2012.csv", index=False)


if __name__ == "__main__":
    main()