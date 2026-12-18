Run these in order from the airline_merger_analysis folder. All CSVs are saved in data.

python code/data_preparation/build_route_summary.py

Creates route_summary_2010_through_2013.csv

python code/data_preparation/build_market_shares.py

Creates market_shares_2010_through_2013.csv

python code/route_selection/identify_treated_routes.py

Creates treated_routes_2010_through_2012.csv

python code/route_selection/identify_control_routes.py

Creates control_routes_2010_through_2012.csv

python code/route_matching/v2/score_route_pairs.py

Creates pairs.csv

Once you have pairs.csv, run either of these to plot the results.

python code/route_matching/v2/plot_rmse_boxplot.py

python code/route_matching/v2/plot_rmse_scatter.py

To compare two routes, change the airport codes in plot_route_pair.py and run

python code/route_matching/v2/plot_route_pair.py
