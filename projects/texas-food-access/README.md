# Dallas County food access

**Question:** How sensitive is a pilot shortlist to the USDA threshold used to screen for low income and low grocery access?

The 2019 USDA Large Retailer Access Map and year-matched Census geography were joined by 11-digit tract ID. County selection uses FIPS 48113. Both measures use 10 miles outside urban areas; in urban areas the thresholds are 0.5 and 1 mile.

| Screen | Dallas County tracts |
|---|---:|
| Flagged under both measures | 91 |
| Flagged under the more inclusive half-mile measure only | 159 |
| Neither measure | 278 |
| No atlas match | 1 |

**Interpretation.** The shortlist expands from 91 to 250 with the half-mile urban rule. Confirm site conditions and partner feasibility with current data. Tract classifications describe geography. They do not measure an individual household's grocery access or pilot impact.

![Dallas County food access map](../../docs/assets/food-access-map.png)

[Interactive HTML map](../../docs/assets/food-access-map.html) · [Tract screening table](../../docs/assets/food-access-dallas.csv) · [Evaluation protocol](evaluation-protocol.md) · [Build code](build.py)

**Quality checks.** Tract IDs are unique on both sides, geometries are valid, atlas flags are binary and nested as expected, and every Dallas County atlas tract has a geometry. The unmatched geometry remains explicitly marked. The 2019 Census boundary file uses the tract geography appropriate for this vintage of USDA data.

**Reproduce.** Use the root build script or run `python build.py <atlas.zip> <tracts.zip> <output-dir>` after installing the root requirements. The map uses Leaflet and an OpenStreetMap basemap. The static PNG and CSV offer offline views.
