import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress
import numpy as np

def load_data():
    df = pd.read_csv("/Users/leofeingold/Desktop/airline_merger_analysis/data/pairs.csv")
    return df

def plot_data(df):
    x = df["train_rmse"]
    y = df["validation_rmse"]

    slope, intercept, r, p, se = linregress(x, y)

    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept

    plt.figure(figsize=(10, 6))
    plt.scatter(x, y, alpha=0.4)
    plt.plot(x_line, y_line, color="red", linewidth=2)
    plt.xlabel("Train RMSE")
    plt.ylabel("Validation RMSE")
    plt.title(f"Training vs Validation RMSE (R^2 = {r**2:.3f})")
    plt.grid(alpha=0.3)
    plt.show()

def main():
    df = load_data()
    plot_data(df)

if __name__ == "__main__":
    main()