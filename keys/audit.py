"""Independent catalogue counts and CSV-only comparison, Zeel Patel."""

import csv
import gzip
import json
from pathlib import Path
import sys
import recover


def run(path, out):
    with gzip.open(recover.HERE / "observations.json.gz", "rt") as f:
        api = {int(k): v for k, v in json.load(f).items()}
    names, rows = recover.parse(path)
    test = recover.heldout(rows)
    out.mkdir(exist_ok=True, parents=True)
    # Only the test records are visible here. The recovery function withholds
    # their API contents until after preparing all of the proposals.
    _, _, summary = recover.infer(names, rows, {oid: api[oid] for oid in test})
    assert summary["api_seeds"] == 0
    (out / "csv-only.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)
    positions = 0
    objects = set()
    with (
        path.open(encoding="utf-8-sig", newline="") as source,
        (out / "parmigianino.csv").open("w", newline="") as dest,
    ):
        w = csv.writer(dest)
        w.writerow(
            [
                "object",
                "position_1_based",
                "role",
                "prefix",
                "wikidata",
                "current_ulan",
                "suggested_ulan",
            ]
        )
        for r in csv.DictReader(source):
            if "500029049" not in r["Artist ULAN URL"]:
                continue
            cols = [
                r[k].split("|")
                for k in (
                    "Artist Display Name",
                    "Artist Role",
                    "Artist Prefix",
                    "Artist Wikidata URL",
                    "Artist ULAN URL",
                )
            ]
            for j, (n, role, p, q, u) in enumerate(zip(*cols, strict=True), 1):
                if (
                    q.strip().endswith("/Q9348")
                    and u.strip().endswith("/500029049")
                    and "Parmigianino" in n
                ):
                    oid = int(r["Object ID"])
                    objects.add(oid)
                    positions += 1
                    w.writerow(
                        [oid, j, role.strip(), p.strip(), "Q9348", 500029049, 500012615]
                    )
    assert (positions, len(objects)) == (937, 936)
    print("937 occurrences in 936 distinct records. No attribution changes.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 audit.py MetObjects.csv rebuilt")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
