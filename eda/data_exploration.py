import pandas as pd
import numpy as np

df = pd.read_csv("/Users/leofeingold/Desktop/airline_merger_analysis/data/data_2012/Origin_and_Destination_Survey_DB1BMarket_2012_1.csv")

domestic = df.loc[(df["OriginCountry"] == "US") & (df["DestCountry"] == "US")].copy()
routes = domestic[["Origin", "Dest"]].drop_duplicates().reset_index(drop=True)
print(routes)