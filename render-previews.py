"""Draw three matching homepage previews from the published analysis outputs."""
import importlib
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "docs" / "assets"
FOOD = importlib.import_module("projects.texas-food-access.build")
CMS = importlib.import_module("projects.medicaid-trends.build")

INK = "#193447"
MUTED = "#456171"
BACKGROUND = "#edf4f6"


def frame(title, context, rect):
    fig = plt.figure(figsize=(7.2, 4.5), facecolor=BACKGROUND)
    fig.text(.06, .87, title, fontsize=20, weight="bold", color=INK)
    fig.text(.06, .79, context, fontsize=11, color=MUTED)
    ax = fig.add_axes(rect, facecolor=BACKGROUND)
    ax.spines[["right", "top", "left", "bottom"]].set_visible(False)
    ax.tick_params(axis="both", labelsize=10, length=0, pad=6, colors=MUTED)
    return fig, ax


def save(fig, name):
    fig.savefig(ASSETS / f"{name}-preview.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


def healthcare():
    results = pd.read_csv(ASSETS / "meps-adjusted.csv")
    rows = results[results.income.eq("Below 200%")].set_index("insurance").loc[
        ["Public only", "Uninsured", "Any private"]
    ]
    fig, ax = frame("Annual medical spending", "Adults below twice the poverty threshold", [.23, .16, .69, .54])
    ax.set_yticks([0, 1, 2], ["Public only", "Uninsured", "Any private"])
    ax.invert_yaxis()
    ax.set(xlim=(0, 1200), ylim=(2.5, -.7), xticks=[0, 400, 800, 1200])
    ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
    ax.grid(axis="x", color="#d2dfe4")
    ax.set_axisbelow(True)
    for y, row in enumerate(rows.itertuples()):
        color = "#147267" if y == 0 else "#315a89"
        ax.hlines(y, row.spending_low, row.spending_high, color=color, linewidth=2)
        ax.scatter(row.spending, y, color=color, s=45, zorder=3)
        ax.annotate(f"${row.spending:,.0f}", (row.spending, y), xytext=(0, 8),
                    textcoords="offset points", ha="center", color=INK, weight="semibold", fontsize=11)
    save(fig, "healthcare")


def grocery():
    shapes = gpd.read_file(ROOT / "data" / "raw" / "tracts.zip")
    tracts = pd.read_csv(ASSETS / "food-access-dallas.csv", dtype={"tract": str})
    county = shapes.loc[shapes.GEOID.str.startswith("48113"), ["GEOID", "geometry"]]
    county = county.rename(columns={"GEOID": "tract"}).merge(tracts, on="tract", validate="one_to_one")
    fig, ax = frame("Dallas County grocery access", "Where a mobile pilot could look first", [.045, .06, .53, .67])
    counts = county.screen.value_counts()
    labels = ["Longer distance rule", "Half-mile urban rule only", "Outside shortlist", "USDA data unavailable"]
    for index, ((category, (color, _, _)), label) in enumerate(zip(FOOD.MAP_CATEGORIES.items(), labels)):
        county.loc[county.screen.eq(category)].plot(ax=ax, color=color, edgecolor="#667b88", linewidth=.25)
        y = .64 - index * .142
        fig.text(.58, y, str(counts[category]), fontsize=15, weight="bold", color=INK,
                 bbox={"facecolor": color if index > 1 else "#ffffff", "edgecolor": color, "linewidth": 1.5,
                       "boxstyle": "round,pad=0.3"})
        fig.text(.70, y + .003, label, fontsize=10.8, color=INK)
    ax.set_axis_off()
    save(fig, "grocery")


def medicaid():
    data = pd.read_csv(ASSETS / "medicaid-state-month.csv", parse_dates=["month"])
    fig, ax = frame("Medicaid and CHIP enrollment", "Four states compared with January 2023", [.13, .16, .77, .50])
    for state, group in data.groupby("state"):
        ax.plot(group.month, group.enrollment_index, color=CMS.COLORS[state], lw=2.6 if state == "TX" else 1.8,
                label=state)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set(yticks=[60, 80, 100], ylim=(59, 106))
    ax.grid(axis="y", color="#d2dfe4")
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", bbox_to_anchor=(1, 1.18), ncol=4, frameon=False, fontsize=10)
    save(fig, "medicaid")


if __name__ == "__main__":
    healthcare()
    grocery()
    medicaid()
