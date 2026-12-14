# Dallas County food access

**Question.** Where in Dallas County should a food bank look first for a mobile grocery pilot, and how much does the shortlist change when a half-mile grocery trip counts as a potential barrier?

**What the map shows.** Each shape is a census tract, a small area defined by the U.S. Census Bureau. The project joined USDA’s 2019 access data to tract boundaries by tract ID. In tracts USDA classifies as low income, it compares two rules for identifying long grocery distances. Under either rule, at least 500 people or 33% of residents must live beyond the cutoff from their nearest supermarket, supercenter, or large grocery store. The urban cutoff changes from 1 mile to ½ mile. The rural cutoff stays at 10 miles.

| Map color | What the color represents | Tracts |
|---|---|---:|
| Dark blue | Low-income tracts that qualify under the longer rule of over 1 mile in urban areas or 10 miles in rural areas | 91 |
| Orange | Additional low-income urban tracts that qualify only under the ½-mile rule | 159 |
| Light gray | Tracts outside the shortlist under both rules | 278 |
| White | Tract with no matching USDA data | 1 |

**Where to start.** Start with field visits in blue areas because the income and distance criteria still hold under the longer rule. Review orange tracts where residents report access barriers or transit is limited. Ask residents about grocery trips, check current large stores and small markets, and verify accessible host sites with local partners. The evaluation protocol proposes measuring grocery difficulty before launch and after 12 weeks.

**What remains unknown.** The 2019 store data and straight-line distances leave open whether grocery trips are difficult today. Store prices, hours, transit schedules, safety, and residents’ priorities affect how useful a stop would be. The map screens areas for follow-up. Future evaluation would measure whether a pilot improved access.

![Dallas County food access map](../../docs/assets/food-access-map.png)

[Live interactive map](https://sthomp5211.github.io/data-analyst-portfolio/assets/food-access-map.html?v=grocery-access-20261214) · [Tract screening table](../../docs/assets/food-access-dallas.csv) · [Evaluation protocol](evaluation-protocol.md) · [Build code](build.py)

[USDA map definitions](https://www.ers.usda.gov/data-products/food-access-research-atlas/documentation/large-retailer-access-map-reference-guide)

**Quality checks.** Tract IDs are unique on both sides, geometries are valid, atlas flags are binary and nested as expected, and every Dallas County atlas tract has a geometry. The unmatched geometry remains explicitly marked. The 2019 Census boundary file uses the tract geography appropriate for this vintage of USDA data.

**Reproduce.** Use the root build script or run `python build.py <atlas.zip> <tracts.zip> <output-dir>` after installing the root requirements. The map uses Leaflet and an OpenStreetMap basemap. The static PNG and CSV offer offline views.
