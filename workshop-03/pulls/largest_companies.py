"""Turn the saved Firecrawl scrape of Wikipedia's "List of largest companies
in the United States by revenue" into a CSV of its first table (the largest
public companies).

Input:  workshop-03/data/largest_companies_scrape.json  (Firecrawl scrape output)
Output: workshop-03/data/largest_companies.csv

Cell values are kept as the page shows them. Only markdown formatting is
removed: a link becomes its text, an image becomes its alt text (the
Increase/Decrease arrows), and <br> becomes a space.
"""

import csv
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
IN_FILE = REPO_ROOT / "workshop-03" / "data" / "largest_companies_scrape.json"
OUT_FILE = REPO_ROOT / "workshop-03" / "data" / "largest_companies.csv"
SECTION = "## List of the largest public / publicly traded companies"

IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
# Link text may hold escaped brackets like \[1\]; the URL may hold (...) and a "title".
LINK = re.compile(r"\[((?:\\.|[^\]\\])*)\]\((?:[^()\s]|\([^)]*\))*(?:\s+\"[^\"]*\")?\)")


def clean(cell: str) -> str:
    cell = IMAGE.sub(r"\1", cell)
    cell = LINK.sub(r"\1", cell)
    cell = re.sub(r"<br\s*/?>", " ", cell)
    cell = cell.replace("\\[", "[").replace("\\]", "]").replace("\\|", "|")
    return re.sub(r"\s+", " ", cell).strip()


def split_row(line: str) -> list[str]:
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [clean(p) for p in parts[1:-1]]


def main() -> None:
    markdown = json.loads(IN_FILE.read_text(encoding="utf-8"))["markdown"]
    lines = markdown.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == SECTION)
    except StopIteration:
        sys.exit("Section heading not found in the scrape. Nothing was saved.")

    table = []
    for line in lines[start + 1:]:
        if line.startswith("|"):
            table.append(line)
        elif table:
            break
    if len(table) < 3:
        sys.exit("No table found under the section heading. Nothing was saved.")

    header = split_row(table[0])
    rows = [split_row(l) for l in table[2:]]  # table[1] is the --- separator
    bad = [r for r in rows if len(r) != len(header)]
    if bad:
        sys.exit(f"{len(bad)} rows do not match the header width. Nothing was saved.")

    with OUT_FILE.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"Saved {len(rows)} rows, {len(header)} columns to {OUT_FILE.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
