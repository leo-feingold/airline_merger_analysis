import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


def load_data():
    df = pd.read_csv("data/pairs_v3.csv")
    return df


def group_data(df):

    df = df.dropna(subset=["validation_rmse"]).copy()

    for route in ["treated", "control"]:
        airports = df[[f"{route}_origin", f"{route}_dest"]]
        df[route] = airports.min(axis=1) + "-" + airports.max(axis=1)

    df["match"] = df["treated"] + " / " + df["control"]

    bins = [0, 2.5, 5, 7.5, 10, 12.5, 15, np.inf]
    labels = ["0-2.5", "2.5-5", "5-7.5", "7.5-10", "10-12.5", "12.5-15", "15+"]

    df["train_group"] = pd.cut(df["train_rmse"], bins=bins, labels=labels, right=False)

    return df


def print_summary(df):

    summary = df.groupby("train_group", observed=True)["validation_rmse"].agg(
        ["count", "mean", "median", "std", "min", "max"]
    )

    for column in ["match", "treated", "control"]:
        summary[column] = df.groupby("train_group", observed=True)[column].nunique()

    print(summary.round(2))


def plot_data(df):

    validation_groups = []
    tick_labels = []

    for label, group in df.groupby("train_group", observed=True):

        errors = group["validation_rmse"].dropna()

        if errors.empty:
            continue

        validation_groups.append(errors)
        tick_labels.append(
            f"{label}\nTotal: {len(errors)}\n"
            f"Distinct: {group['match'].nunique()}\n"
            f"Treated: {group['treated'].nunique()}\n"
            f"Controls: {group['control'].nunique()}"
        )

    plt.figure(figsize=(12, 7))
    plt.boxplot(validation_groups)
    plt.xticks(range(1, len(tick_labels) + 1), tick_labels)
    plt.xlabel("Training RMSE (2010-2012)")
    plt.ylabel("Validation RMSE (2013)")
    plt.title("Validation RMSE by Training RMSE\nTotal includes both directions. Other counts ignore direction.")
    plt.tight_layout()
    plt.grid(axis="y", alpha=0.3)
    plt.show()


def main():
    df = load_data()
    df = group_data(df)
    print_summary(df)
    plot_data(df)


if __name__ == "__main__":
    main()
