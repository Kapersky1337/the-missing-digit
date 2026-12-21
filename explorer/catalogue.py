"""Create a compressed, read-only display index. No live API required."""

import csv, gzip, json, sys, hashlib
from pathlib import Path

root = Path(sys.argv[1])
csvpath = Path(sys.argv[2])
assert (
    hashlib.file_digest(csvpath.open("rb"), "sha256").hexdigest()
    == "99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288"
)
with gzip.open(root / "keys/repair.csv.gz", "rt") as f:
    patch = {
        int(oid): (token, seq, basis)
        for oid, token, seq, basis in list(csv.reader(f))[1:]
    }
with gzip.open(root / "keys/observations.json.gz", "rt") as f:
    obs = json.load(f)
with (root / "keys/supplement.csv").open() as f:
    for oid, token, seq, basis in list(csv.reader(f))[1:]:
        assert int(oid) not in patch
        patch[int(oid)] = (token, seq, basis)
assert len(patch) == 289613
codes = {}
records = []
with csvpath.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        token = row["Constituent ID"].strip()
        if not token:
            continue
        oid = int(row["Object ID"])
        names = [s.strip() for s in row["Artist Display Name"].split("|")]
        k = tuple(codes.setdefault(n, len(codes)) for n in names)
        _, seq, status = patch.get(oid, (token, "", "none"))
        assert not seq or (
            seq.replace("|", "")[:-1] == token and len(seq.split("|")) == len(k)
        )
        verified = str(oid) in obs and sorted(seq.split("|")) == sorted(
            str(x[0]) for x in obs[str(oid)]
        )
        status = (
            3
            if verified
            else {
                "none": 0,
                "anchor": 1,
                "inferred": 2,
                "same_object": 4,
                "same_credits": 5,
            }[status]
        )
        records.append([oid, k, token, seq, status])
assert len(records) == 304000
raw = json.dumps(
    [list(codes), records], separators=(",", ":"), ensure_ascii=False
).encode()
Path("names.gz").write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
