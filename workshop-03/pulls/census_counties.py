"""Pull total population and median household income for every California
county from the most recent ACS 5-year dataset on the Census Data API.

Writes workshop-03/data/census_counties.csv.
The API key is read from CENSUS_API_KEY in the repo-root .env and is never
printed; the request address is shown with the key replaced by KEY.
"""

import csv
import datetime
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_FILE = REPO_ROOT / "workshop-03" / "data" / "census_counties.csv"

BASE = "https://api.census.gov/data"
DATASET = "acs/acs5"
VARIABLES = {
    "B01003_001E": "total_population",
    "B19013_001E": "median_household_income",
}
STATE_FIPS = "06"  # California


def latest_acs5_year() -> int:
    """Return the newest vintage whose ACS 5-year metadata page exists."""
    this_year = datetime.date.today().year
    for year in range(this_year, this_year - 6, -1):
        r = requests.get(f"{BASE}/{year}/{DATASET}.json", timeout=30)
        if r.status_code == 200:
            return year
    sys.exit("No ACS 5-year dataset found in the last six years.")


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    key = os.getenv("CENSUS_API_KEY")
    if not key:
        sys.exit("CENSUS_API_KEY is not set in .env. Nothing was pulled.")

    year = latest_acs5_year()
    url = f"{BASE}/{year}/{DATASET}"
    get = "NAME," + ",".join(VARIABLES)
    query = f"get={get}&for=county:*&in=state:{STATE_FIPS}"

    print("Request:", f"{url}?{query}&key=KEY")

    r = requests.get(f"{url}?{query}&key={key}", timeout=60)
    try:
        rows = r.json()
    except ValueError:
        sys.exit(f"API did not return data (HTTP {r.status_code}). Nothing was saved.")
    if r.status_code != 200 or len(rows) < 2:
        sys.exit(f"API returned no data rows (HTTP {r.status_code}). Nothing was saved.")

    header, data = rows[0], rows[1:]
    idx = {name: header.index(name) for name in header}

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "state_fips", "county_fips", "county_name", *VARIABLES.values()])
        for row in data:
            w.writerow([
                year,
                row[idx["state"]],
                row[idx["county"]],
                row[idx["NAME"]],
                *(row[idx[v]] for v in VARIABLES),
            ])

    print(f"Saved {len(data)} rows to {OUT_FILE.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
