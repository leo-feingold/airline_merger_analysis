Run these in order from the airline_merger_analysis folder. The CSVs go in data.

python code/data_preparation/build_route_summary.py # creates route_summary_2010_through_2013.csv

python code/data_preparation/build_market_shares.py # creates market_shares_2010_through_2013.csv

python code/route_selection/identify_treated_routes.py # creates treated_routes_2010_through_2012.csv

python code/route_selection/identify_control_routes.py # creates control_routes_2010_through_2012.csv

python code/route_matching/v2/score_route_pairs.py # creates pairs.csv

If you already have pairs.csv, start here.

python code/route_matching/v2/plot_rmse_boxplot.py

python code/route_matching/v2/plot_rmse_scatter.py

To compare two routes, set the airport codes in plot_route_pair.py first.

python code/route_matching/v2/plot_route_pair.py

v1: Euclidean distance matching.
v2: RMSE matching with training and validation.
v3: RMSE matching with geographic exclusions and improved sample reporting.
