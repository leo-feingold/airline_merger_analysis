# How to run the analysis

Run everything from the main `airline_merger_analysis` folder. The first time through, run `python -m pip install -r requirements.txt`.

You'll need all four quarters of DB1B Market data for each year from 2010 through 2013. Keep the raw files in their yearly folders, e.g. `data/data_2010/Origin_and_Destination_Survey_DB1BMarket_2010_1.csv`.

If you're rebuilding everything, move the five CSVs listed below to a backup folder first so you can compare the results.

## 1. Build the route summaries and market shares

```bash
python code/data_preparation/build_route_summary.py
python code/data_preparation/build_market_shares.py
```

The first script creates `data/route_summary_2010_through_2013.csv` with one row per route per quarter. The second creates `data/market_shares_2010_through_2013.csv` with each airline's share of that route each quarter.

## 2. Identify treated and control routes

```bash
python code/route_selection/identify_treated_routes.py
python code/route_selection/identify_control_routes.py
```

These use the 2010–2012 market shares to create `data/treated_routes_2010_through_2012.csv` and `data/control_routes_2010_through_2012.csv`, respectively.

## 3. Score the route pairs

```bash
python code/route_matching/v2/score_route_pairs.py
```

This takes the route summary and both route lists and creates `data/pairs.csv`. Each row gives us the RMSE for one treated route and one eligible control using quarterly fare changes in 2010–2012 (training) and 2013 (validation).

## 4. Look at the results

If you already have `pairs.csv`, you can go straight to these plots.

```bash
python code/route_matching/v2/plot_rmse_boxplot.py
python code/route_matching/v2/plot_rmse_scatter.py
```

The boxplot script also prints summary statistics by training RMSE group. The scatterplot shows the regression line and R².

To compare two specific routes, change the four airport codes at the top of `main()` in `plot_route_pair.py` and run the following command. This only needs the route summary.

```bash
python code/route_matching/v2/plot_route_pair.py
```

## Optional — original nearest-neighbor approach (v1)

You can skip this for v2. After step 2, run the following to save the closest matches for each treated route and plot one of them.

```bash
mkdir -p data/similar_routes_2010_through_2012
python code/route_matching/v1/find_nearest_routes.py
python code/route_matching/v1/plot_nearest_routes.py
```

Change `target_origin` and `target_dest` in the plotting script to look at a different treated route.
