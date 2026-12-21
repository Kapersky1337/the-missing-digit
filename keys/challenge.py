"""Prospective checks on fresh objects after freezing the patch. Zeel Patel."""

import csv
import gzip
import json
import random
import sys
from hashlib import sha256
from pathlib import Path

import recover

HERE = Path(__file__).parent


def select(source):
    assert sha256(source.read_bytes()).hexdigest() == recover.SHA
    with gzip.open(HERE / "observations.json.gz", "rt") as f:
        old = set(json.load(f))
    with gzip.open(HERE / "repair.csv.gz", "rt") as f:
        ids = {r["object_id"]: r for r in csv.DictReader(f)}
    india = []
    with source.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            i = row["Object ID"]
            if (
                row["Country"] == "India"
                and row["Constituent ID"].strip()
                and i not in old
            ):
                india.append(i)
    rng = random.Random(210126)
    first = rng.sample(sorted(india, key=int), 100)
    skip = old | set(india)
    # One representative per distinct proposed sequence, sampled uniformly.
    buckets = {"inferred": {}, "anchor": {}}
    for i, r in ids.items():
        if i not in skip:
            buckets[r["basis"]].setdefault(r["candidate_ids_csv_order"], []).append(i)
    samples = {"India": first}
    for group, pool in buckets.items():
        samples[group] = [rng.choice(pool[k]) for k in rng.sample(sorted(pool), 400)]
    with sys.stdout as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["sample", "object", "basis", "prediction"])
        for group, objects in samples.items():
            for o in objects:
                pred = ids.get(o, {})
                w.writerow(
                    [
                        group,
                        o,
                        pred.get("basis", ""),
                        pred.get("candidate_ids_csv_order", ""),
                    ]
                )


if __name__ == "__main__":
    select(Path(sys.argv[1]))
