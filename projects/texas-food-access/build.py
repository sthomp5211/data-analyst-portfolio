"""Build the Dallas County screening table, static preview, and interactive map."""
import argparse
from html import escape
import pathlib
import zipfile

import folium
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd

MAP_CATEGORIES = {
    "Flagged at both thresholds": (
        "#234f84", "Start here · longer grocery distances",
        "Low-income tract that qualifies at over 1 mile in urban areas or over 10 miles in rural areas.",
    ),
    "Flagged at half-mile only": (
        "#bc571e", "Also review · half-mile rule only",
        "Low-income urban tract that qualifies only at the ½-mile cutoff.",
    ),
    "Neither threshold": (
        "#dce5ec", "Outside this shortlist",
        "Does not meet the combined income and distance criteria under either rule.",
    ),
    "No atlas record": (
        "#ffffff", "Data unavailable",
        "A census tract boundary with no matching USDA record.",
    ),
}
MAP_TITLE = "Where could a mobile grocery pilot start?"
MAP_DESCRIPTION = (
    "Each shape is a Dallas County census tract. Blue and orange mark places USDA classified "
    "as low-income where at least 500 people or 33% of residents lived beyond the indicated "
    "distance from the nearest supermarket, supercenter, or large grocery store."
)
MAP_SOURCE = "Source: USDA 2019 store data and 2010 census tract geography. Distances are straight-line estimates."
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
    counts = data.screen.value_counts().reindex(MAP_CATEGORIES, fill_value=0)
    summary = counts.rename_axis("screen").reset_index(name="tract_count")
    summary.to_csv(out / "food-access-counts.csv", index=False)
    bounds = data.total_bounds
    interactive = folium.Map(
        tiles="OpenStreetMap", control_scale=True, scroll_wheel_zoom=False,
        width="100%", height=580,
    )
    interactive.get_root().header.add_child(folium.Element("""
        <title>Dallas County mobile grocery pilot map</title>
        <style>
          body { margin:0; background:#f1f5f7; color:#163347; font:16px/1.5 system-ui,sans-serif; }
          .map-context { max-width:900px; margin:auto; padding:24px 18px 16px; }
          .map-context h1 {font-size:clamp(1.5rem,5vw,2.3rem); line-height:1.15; margin:.35em 0;}
          .map-context h2 { font-size:1.1rem; margin:0 0 .5rem; }
          .map-context p { margin:.55rem 0; }
          .map-context a {color:#104d83; text-decoration:underline;}
          .map-context ul {list-style:none; padding:0; margin:0; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.65rem 1.2rem;}
          .map-context li { display:grid; grid-template-columns:1rem 1fr; gap:.5rem; }
          .map-context i { width:1rem; height:1rem; margin-top:.2rem; border:1px solid #536574; border-radius:3px; }
          @media(max-width:620px) { .map-context ul { grid-template-columns:1fr; } }
        </style>
    """))
    legend_items = "".join(
        f'<li><i aria-hidden="true" style="background:{color}"></i><span><strong>'
        f'{escape(title)} ({counts[key]})</strong><br>{escape(detail)}</span></li>'
        for key, (color, title, detail) in MAP_CATEGORIES.items()
    )
    interactive.get_root().html.add_child(folium.Element(f"""
        <section class="map-context" aria-labelledby="map-title">
          <nav aria-label="Portfolio navigation"><a href="../#dallas">Back to portfolio</a> · <a href="../dallas-brief.html">Read the project brief</a></nav>
          <h1 id="map-title">{escape(MAP_TITLE)}</h1>
          <p>{escape(MAP_DESCRIPTION)}</p>
          <h2>What the colors mean</h2>
          <ul>{legend_items}</ul>
          <p><strong>How to use the map.</strong> Visit blue areas first to verify where a mobile stop
              could help. Consider orange areas where transit is limited or residents report grocery barriers.
              Check current stores, travel routes, and accessible host locations before choosing a site.</p>
          <p>Tap, click, or hover over a tract for details. {escape(MAP_SOURCE)}
              <a href="food-access-dallas.csv">Download tract data</a>.</p>
        </section>
    """))
    interactive.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])
    for key, (color, title, detail) in MAP_CATEGORIES.items():
        subset = data.loc[data.screen.eq(key), ["tract", "poverty_label", "geometry"]].copy()
        if subset.empty:
            continue
        subset["map_category"] = title
        subset["rule"] = detail
        fields = ["tract", "map_category", "rule", "poverty_label"]
        aliases = ["Census tract", "Map category", "USDA criteria", "Atlas poverty rate"]
        folium.GeoJson(
            subset,
            name=title,
            style_function=lambda feature, color=color: {"fillColor": color, "color": "#374957", "weight": 0.75, "fillOpacity": 0.86},
            highlight_function=lambda feature: {"weight": 2, "fillOpacity": 1},
            tooltip=folium.GeoJsonTooltip(fields=fields, aliases=aliases),
            popup=folium.GeoJsonPopup(fields=fields, aliases=aliases, max_width=285),
        ).add_to(interactive)
    html = interactive.get_root().render()
    (out / "food-access-map.html").write_text(
        "\n".join(line.rstrip() for line in html.splitlines()) + "\n", encoding="utf-8",
    )

    fig = plt.figure(figsize=(8, 10), facecolor="#ffffff")
    ax = fig.add_axes([0.055, 0.307, 0.89, 0.57])
    for key, (color, _, _) in MAP_CATEGORIES.items():
        subset = data[data.screen.eq(key)]
        if not subset.empty:
            subset.plot(ax=ax, color=color, edgecolor="#536574", linewidth=0.35)
    ax.set_axis_off()
    ax.annotate("N", xy=(0.966, 0.98), xytext=(0.966, 0.9), xycoords="axes fraction",
                ha="center", color="#163347", fontweight="bold",
                arrowprops={"arrowstyle": "-|>", "color": "#163347"})
    fig.text(0.055, 0.958, MAP_TITLE, fontsize=20, fontweight="bold", color="#163347")
    fig.text(0.055, 0.905,
             "Dallas County | Each shape is a census tract. Blue and orange show low-income tracts\n"
             "where 500 or more people, or at least 33% of residents, lived far from a large grocery store.",
             fontsize=11, color="#334f60", linespacing=1.35)
    fig.text(0.055, 0.277, "What the colors mean", fontsize=13, fontweight="bold", color="#163347")
    for index, (key, (color, title, detail)) in enumerate(MAP_CATEGORIES.items()):
        y = 0.245 - index * 0.056
        fig.add_artist(Rectangle((0.055, y - 0.005), 0.023, 0.019, transform=fig.transFigure,
                                 facecolor=color, edgecolor="#536574"))
        fig.text(0.092, y, f"{title} ({counts[key]})", fontsize=12, fontweight="bold", color="#163347")
        fig.text(0.092, y - 0.021, detail, fontsize=10.25, color="#334f60")
    fig.text(0.055, 0.025, MAP_SOURCE, fontsize=8.5, color="#334f60")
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
