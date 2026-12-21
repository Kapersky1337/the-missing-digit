"""Collect the three fields to display from the verified December extract."""
import csv
import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "keys/grouping/data/dec14.csv"
with path.open(encoding="utf-8", newline="") as source:
    rows = list(csv.DictReader(source))
if len(rows) != 417 or any(r["Constituent ID"] != "16229" for r in rows):
    raise ValueError("Unexpected grouping sample")
print(json.dumps([
    [r["Object ID"], r["Title"], " ".join(
        r[k].strip() for k in ("Artist Prefix", "Artist Display Name", "Artist Suffix")
        if r[k].strip()
    ), 0 if r["Artist Display Name"] == "Frederic Remington" else
       1 if r["Artist Display Name"].startswith("Rembrandt") else 2]
    for r in rows
], separators=(",", ":")).replace("<", r"\u003c"))
