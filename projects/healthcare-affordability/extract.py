"""Export documented MEPS columns to local working storage for R."""
import pathlib
import sys
import zipfile

import pandas as pd

COLUMNS = ["DUPERSID", "AGE23X", "INSCOV23", "POVCAT23", "TOTSLF23",
           "VARSTR", "VARPSU", "PERWT23F", "SEX", "REGION23"]

with zipfile.ZipFile(sys.argv[1]) as archive, archive.open("h251.dta") as source:
    data = pd.read_stata(source, columns=COLUMNS, convert_categoricals=False)
assert data.DUPERSID.is_unique, "Expected one row per MEPS person"
target = pathlib.Path(sys.argv[2])
target.parent.mkdir(parents=True, exist_ok=True)
data.to_csv(target, index=False)
