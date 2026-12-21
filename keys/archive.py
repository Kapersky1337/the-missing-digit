"""Compare a frozen proposal with an older catalogue, then build a separate historical supplement."""

import csv
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import recover

HERE = Path(__file__).parent
OLD = "bed6ed6220bd4d3b0c76c03f1bb254d5b95f3a73e4e771f4545cbbd6e3bcba61"


def run(old, now, dest):
    for path, digest in [(old, OLD), (now, recover.SHA)]:
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(path)
    dest.mkdir(exist_ok=True, parents=True)
    count = Counter()
    catalog = {}
    signatures = {}
    with old.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            nums = row["Constituent ID"].strip()
            if not nums:
                continue
            names = row["Artist Display Name"]
            if len(nums.split("|")) != len(names.split("|")) or not all(
                s.isdecimal() for s in nums.split("|")
            ):
                count["old_bad_format"] += 1
                continue
            oid = row["Object ID"]
            assert oid not in catalog
            catalog[oid] = (names, nums)
            k = tuple(row[f] for f in recover.FIELDS)
            if k in signatures and signatures[k] != nums:
                signatures[k] = None
            else:
                signatures[k] = nums
    count["old_parseable"] = len(catalog)
    with gzip.open(HERE / "repair.csv.gz", "rt") as f:
        proposed = {o: (p, b) for o, t, p, b in list(csv.reader(f))[1:]}
    with (
        now.open(encoding="utf-8-sig", newline="") as f,
        (dest / "supplement.csv").open("w", newline="") as g,
        (dest / "differences.csv").open("w", newline="") as h,
    ):
        more = csv.writer(g)
        issues = csv.writer(h)
        more.writerow(["object_id", "original_token", "ids_from_2021", "evidence"])
        issues.writerow(
            ["object_id", "original_token", "candidate", "ids_from_2021", "basis"]
        )
        for row in csv.DictReader(f):
            o = row["Object ID"]
            names = row["Artist Display Name"]
            token = row["Constituent ID"].strip()
            if not token:
                continue
            if o not in catalog or names != catalog[o][0]:
                if o not in proposed:
                    seq = signatures.get(tuple(row[f] for f in recover.FIELDS))
                    if seq and seq.replace("|", "")[:-1] == token:
                        count["additional_matching_credits"] += 1
                        more.writerow([o, token, seq, "same_credits"])
                continue
            count["stable_object_and_names"] += 1
            oldnums = catalog[o][1]
            fit = oldnums.replace("|", "")[:-1] == token
            if fit:
                count["stable_also_token_fit"] += 1
            if o in proposed:
                p, b = proposed[o]
                count[b + "_compared"] += 1
                if oldnums == p:
                    count[b + "_exact"] += 1
                else:
                    count["differences"] += 1
                    if fit:
                        count["differences_which_also_fit"] += 1
                    issues.writerow([o, token, p, oldnums, b])
            elif fit:
                count["additional"] += 1
                more.writerow([o, token, oldnums, "same_object"])
    print(count)
    (dest / "archive.json").write_text(json.dumps(count, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
