import pandas as pd

route_quarter = ["Year", "Quarter", "Origin", "Dest"]


def load_market_shares():

    '''
    Load previously calculated airline market shares
    '''

    df = pd.read_csv("data/market_shares_2010_through_2013.csv")
    df = df[df["Year"] < 2013]

    return df


def get_merging_carrier_shares(df):

    '''
    Get American and US Airways revenue shares for each route-quarter
    '''

    shares = df.pivot(
        index=route_quarter,
        columns="TkCarrier",
        values="revenue_share"
    )

    shares = shares.reindex(columns=["AA", "US"]).fillna(0)

    return shares.reset_index()


def identify_control_routes(df, max_share, min_quarters=8):

    '''
    Identify routes where neither carrier exceeds the maximum market-share threshold in any observed quarter
    '''

    summary = df.groupby(["Origin", "Dest"]).agg(
        max_AA_share=("AA", "max"),
        max_US_share=("US", "max"),
        observed_quarters=("Quarter", "size")
    ).reset_index()

    controls = summary.loc[
        (summary["max_AA_share"] <= max_share)
        & (summary["max_US_share"] <= max_share)
        & (summary["observed_quarters"] >= min_quarters)
    ].copy()

    controls = controls.drop(["max_AA_share", "max_US_share", "observed_quarters"], axis=1)
    return controls

def main():

    max_share = 0.001
    min_quarters = 12

    market_shares = load_market_shares()

    carrier_shares = get_merging_carrier_shares(market_shares)

    control_routes = identify_control_routes(carrier_shares, max_share, min_quarters)

    print(control_routes.head(20))
    print(f"Qualifying Routes: {len(control_routes)}")

    control_routes.to_csv("data/control_routes_2010_through_2012.csv", index=False)


if __name__ == "__main__":
    main()