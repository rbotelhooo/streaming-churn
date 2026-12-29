"""Draw the chart of the final test for the README.

It reads only reports/final_main.csv, which has totals and no customer data.
Run it from the main folder: python scripts/plot_final_results.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

REPORTS = Path(__file__).resolve().parent.parent / "reports"
MONTHS = {"2016-12": "December", "2017-01": "January", "2017-02": "February"}
MODELS = {"rule": ("Simple rule", "#00b894"), "logistic": ("Logistic regression", "#f47230"), "lightgbm": ("LightGBM", "#257de0")}
INK, SOFT, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"

results = pd.read_csv(REPORTS / "final_main.csv").set_index(["month", "model"])

plt.rcParams.update({"font.size": 11, "text.color": INK, "xtick.color": INK, "ytick.color": SOFT})
figure, (left, right) = plt.subplots(1, 2, figsize=(9.2, 4.6), width_ratios=[1.55, 1], facecolor=SURFACE)


def bars(axis, series, width):
    """One group of bars per month, with the value above each bar."""
    for i, (label, colour, values) in enumerate(series):
        places = [m + (i - (len(series) - 1) / 2) * (width + 0.03) for m in range(len(MONTHS))]
        axis.bar(places, values, width=width, color=colour, label=label)
        for x, value in zip(places, values):
            axis.text(x, value + axis.get_ylim()[1] * 0.012, f"{value:.1f}", ha="center", va="bottom", fontsize=10)


left.set_ylim(0, 55)
bars(left, [(label, colour, [results.loc[(m, name), "reached_5pct"] for m in MONTHS]) for name, (label, colour) in MODELS.items()], 0.25)
left.set_title("Churners found at 5% of customers (%)", loc="left", fontsize=12, pad=30)

right.set_ylim(0, 7.5)
bars(right, [("LightGBM", MODELS["lightgbm"][1], [results.loc[(m, "lightgbm"), "predicted_churn_pct"] for m in MONTHS]),
             ("Actual", SOFT, [results.loc[(m, "lightgbm"), "actual_churn_pct"] for m in MONTHS])], 0.32)
right.set_title("Predicted and actual churn (%)", loc="left", fontsize=12, pad=30)

for axis in (left, right):
    axis.set_facecolor(SURFACE)
    axis.set_xticks(range(len(MONTHS)), MONTHS.values())
    axis.tick_params(length=0)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color("#bdbdbd")
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    axis.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncols=3, frameon=False, fontsize=10.5, handlelength=1, handleheight=1,
                columnspacing=1.2, borderaxespad=0.2)

figure.tight_layout(w_pad=3)
figure.savefig(REPORTS / "final_results.png", dpi=200, facecolor=SURFACE)
print("saved reports/final_results.png")
