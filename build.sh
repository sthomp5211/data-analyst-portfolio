#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python_bin="${PYTHON:-python3}"
raw_dir="data/raw"
output_dir="docs/assets"
mkdir -p "$raw_dir" "$output_dir"

download() {
    local url="$1" destination="$2"
    if [ ! -s "$destination" ]; then
        curl --fail --location --silent --show-error --retry 2 "$url" -o "$destination.part"
        mv "$destination.part" "$destination"
    fi
}

download 'https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip' "$raw_dir/meps.zip"
download 'https://www.ers.usda.gov/media/5627/2019-large-retailer-access-map-lram-formerly-known-as-the-food-access-research-atlas-fara-data.zip?v=11243' "$raw_dir/food.zip"
download 'https://www2.census.gov/geo/tiger/GENZ2019/shp/cb_2019_48_tract_500k.zip' "$raw_dir/tracts.zip"
download 'https://download.medicaid.gov/data/pi-dataset-november-2026-release.csv' "$raw_dir/cms.csv"
(cd "$raw_dir" && shasum -a 256 -c ../../sources.sha256)
"$python_bin" projects/healthcare-affordability/extract.py "$raw_dir/meps.zip" "$raw_dir/meps-selected.csv"
Rscript projects/healthcare-affordability/model.R "$raw_dir/meps-selected.csv" "$output_dir"
Rscript projects/healthcare-affordability/plot.R "$output_dir/meps-adjusted.csv" "$output_dir/meps-adjusted-spending.png"
"$python_bin" projects/texas-food-access/build.py "$raw_dir/food.zip" "$raw_dir/tracts.zip" "$output_dir"
"$python_bin" projects/medicaid-trends/build.py "$raw_dir/cms.csv" "$output_dir"
"$python_bin" render-previews.py
