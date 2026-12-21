"""Score frozen predictions against separately collected answers. Never refit."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).parent


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def observations(filename):
    with gzip.open(ROOT / filename, "rt") as f:
        return {oid: [str(p[0]) for p in seq] for oid, seq in json.load(f).items()}


def run():
    for line in (ROOT / "frozen.sha256").read_text().splitlines():
        digest, filename = line.split()
        assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest
    reference = observations("observations.json.gz")
    fresh = observations("fresh.json.gz")
    assert set(fresh).isdisjoint(reference)
    with gzip.open(ROOT / "repair.csv.gz", "rt") as f:
        proposals = {
            row["object_id"]: row["candidate_ids_csv_order"]
            for row in csv.DictReader(f)
        }
    addition = {
        r["object_id"]: r["ids_from_2021"] for r in read_csv(ROOT / "supplement.csv")
    }
    assert set(addition).isdisjoint(proposals)
    assert len(addition) + len(proposals) == 289613
    report = defaultdict(Counter)
    mistakes = []

    def check(label, oid, pred, api):
        c = report[label]
        c["n"] += 1
        if oid not in api:
            c["no_api"] += 1
        elif not pred:
            c["abstain"] += 1
        elif Counter(pred.split("|")) != Counter(api[oid]):
            c["mismatch"] += 1
            mistakes.append([label, oid, pred, api[oid]])
        else:
            c["match"] += 1

    frozen = read_csv(ROOT / "frozen.csv")
    assert set(fresh) <= set(r["object"] for r in frozen)
    for row in frozen:
        oid = row["object"]
        assert row["prediction"] == proposals.get(oid, "")
        group = row["sample"]
        check(group, oid, row["prediction"], fresh)
        if group == "India":
            check(
                "India_plus_archive", oid, row["prediction"] or addition.get(oid), fresh
            )
    for row in read_csv(ROOT / "holdout.csv"):
        oid = row["object"]
        assert oid not in fresh
        check(
            "holdout_plus_archive",
            oid,
            proposals.get(oid) or addition.get(oid),
            reference,
        )
        if oid in addition:
            check("supplement_only_in_holdout", oid, addition[oid], reference)
    print(json.dumps(dict(samples=report, disagreements=mistakes), indent=2))


if __name__ == "__main__":
    run()
