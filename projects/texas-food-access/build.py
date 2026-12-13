"""Build the Dallas County screening table, static preview, and interactive map."""
import argparse
import pathlib
import zipfile

import folium
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLORS = {
    "Flagged at both thresholds": "#325daa",
    "Flagged at half-mile only": "#c46523",
    "Neither threshold": "#dce6ee",
    "No atlas record": "#ffffff",
}
FIELDS = {
    "CensusTract": "tract",
    "Urban": "urban",
    "Pop2010": "population_2010",
    "LowIncomeTracts": "low_income",
    "LILATracts_1And10": "flag_one_mile",
    "LILATracts_halfAnd10": "flag_half_mile",
    "PovertyRate": "poverty_percent",
}


def build(atlas_zip, shape_zip, out):
    with zipfile.ZipFile(atlas_zip) as archive:
        with archive.open("Food Access Research Atlas.csv") as source:
            atlas = pd.read_csv(source, usecols=list(FIELDS), dtype={"CensusTract": str})
    atlas = atlas.rename(columns=FIELDS)
    atlas = atlas[atlas.tract.str.startswith("48113")].copy()
    shapes = gpd.read_file(shape_zip)
    shapes = shapes.loc[shapes.GEOID.str.startswith("48113"), ["GEOID", "geometry"]]
    shapes = shapes.rename(columns={"GEOID": "tract"}).to_crs(4326)
    assert not atlas.empty and not shapes.empty
    assert shapes.geometry.is_valid.all() and not shapes.geometry.is_empty.any()
    assert shapes.tract.is_unique and atlas.tract.is_unique
    flags = ["flag_one_mile", "flag_half_mile"]
    assert atlas[flags].isin([0, 1]).all().all()
    assert atlas.flag_one_mile.le(atlas.flag_half_mile).all()
    atlas_only = sorted(set(atlas.tract) - set(shapes.tract))
    assert not atlas_only, f"Atlas tracts without geometry: {atlas_only}"
    data = shapes.merge(atlas, on="tract", how="left", validate="one_to_one", indicator=True)
    data["screen"] = "Neither threshold"
    data.loc[data.flag_half_mile.eq(1), "screen"] = "Flagged at half-mile only"
    data.loc[data.flag_one_mile.eq(1), "screen"] = "Flagged at both thresholds"
    data.loc[data._merge.eq("left_only"), "screen"] = "No atlas record"
    data["poverty_label"] = data.poverty_percent.map(lambda n: f"{n:.1f}%" if pd.notna(n) else "Unavailable")
    data.drop(columns=["geometry", "_merge", "poverty_label"]).sort_values("tract").to_csv(out / "food-access-dallas.csv", index=False)
    counts = data.screen.value_counts().reindex(COLORS, fill_value=0)
    summary = counts.rename_axis("screen").reset_index(name="tract_count")
    summary.to_csv(out / "food-access-counts.csv", index=False)
    bounds = data.total_bounds
    interactive = folium.Map(tiles="OpenStreetMap", control_scale=True)
    interactive.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])
    for label, color in COLORS.items():
        subset = data.loc[data.screen.eq(label), ["tract", "screen", "poverty_label", "geometry"]]
        if subset.empty:
            continue
        folium.GeoJson(
            subset,
            name=f"{label} ({counts[label]})",
            style_function=lambda feature, color=color: {"fillColor": color, "color": "#374957", "weight": 0.75, "fillOpacity": 0.78},
            highlight_function=lambda feature: {"weight": 2, "fillOpacity": 0.95},
            tooltip=folium.GeoJsonTooltip(fields=["tract", "screen", "poverty_label"], aliases=["Census tract", "Screen", "Atlas poverty rate"]),
        ).add_to(interactive)
    folium.LayerControl(collapsed=False).add_to(interactive)
    interactive.save(out / "food-access-map.html")

    fig, ax = plt.subplots(figsize=(8, 7), layout="constrained")
    for label, color in COLORS.items():
        subset = data[data.screen.eq(label)]
        if not subset.empty:
            subset.plot(ax=ax, color=color, edgecolor="#536574", linewidth=0.3)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=color, edgecolor="#536574", label=f"{label} ({counts[label]})") for label, color in COLORS.items()], loc="lower left", frameon=True)
    ax.set_title("Dallas County grocery access screening\nUSDA 2019 atlas · 2010 census tract geography", loc="left", fontweight="bold")
    ax.set_axis_off()
    fig.savefig(out / "food-access-map.png", dpi=160)
    plt.close(fig)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("atlas_zip", type=pathlib.Path)
    parser.add_argument("shape_zip", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    build(args.atlas_zip, args.shape_zip, args.output)
