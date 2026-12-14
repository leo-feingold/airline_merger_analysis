import pandas as pd

route_quarter = ["Year", "Quarter", "Origin", "Dest"]


def load_market_shares():

    '''
    Load previously calculated airline market shares
    '''

    return pd.read_csv("data/market_shares.csv")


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


def identify_non_treated_routes(df, max_share):

    '''
    Identify route-quarters where both carriers meet the share threshold
    '''

    return df.loc[
        (df["AA"] <= max_share)
        & (df["US"] <= max_share)
    ].copy()


def main():

    max_share = 0.1

    market_shares = load_market_shares()

    carrier_shares = get_merging_carrier_shares(market_shares)

    treated_routes = identify_non_treated_routes(carrier_shares, max_share)

    print(treated_routes.head(20))
    print(f"Qualifying route-quarters: {len(treated_routes)}")

    treated_routes.to_csv("data/non_treated_routes.csv", index=False)


if __name__ == "__main__":
    main()