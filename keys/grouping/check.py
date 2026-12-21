"""Zeel Patel. Verify three supplied extracts and a controlled replay, offline."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OID, CID = "Object ID", "Constituent ID"
TOKEN = "16229"
FULL = {TOKEN + str(i) for i in range(10)}
FIELDS = [OID, "Title", CID, "Artist Role", "Artist Display Name", "Artist Alpha Sort",
          "Artist Prefix", "Artist Suffix"]
EXPECTED = {
    "1205.csv": "6dff6beb94f457a6b77eb85bc6304f1fbecdaae5aff86eebd9b70d4a63d5e45e",
    "2220.csv": "fc654f4249dfa46e148a82511d051c5f1e6ac3c8fdd431c99ab59bce3fa5b1bb",
    "dec14.csv": "40e91fa217d52aeb540769b24714dc271116f724c55a2f2d73fcdc4d8d50d262",
    "search.csv": "4653297ad09f880ce98d2a80ad305e8e6934466974b8ea029276b00bc1766349",
    "proposals.csv": "24f730aaaca18ddebdec4e02670b185bb2e0e6fd68800ddbca742c76b64d46e4",
    "api.csv": "52393c545c0db0e5de2d592887bacd6dbff55c457f779d6f6355e734c59399e0",
}
ORIGINALS = {
    "1205.csv": "bed6ed6220bd4d3b0c76c03f1bb254d5b95f3a73e4e771f4545cbbd6e3bcba61",
    "2220.csv": "418ca33a5b878066e5c3c8efce3a3717bce492b637788e1028489fd83b319dc2",
    "dec14.csv": "99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def confirm(path, expected):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    require(digest == expected, f"Unexpected SHA-256 for {path.name}")


def read(name):
    path = HERE / "data" / name
    confirm(path, EXPECTED[name])
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def index(rows, key=OID):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows) and "" not in result, f"Duplicate or missing {key}")
    return result


def exact_rows(rows, token=TOKEN):
    """An object number and a constituent token live in separate namespaces."""
    return [r for r in rows if r[CID] == token]


def check_key(rows):
    """Conservative check for this single-credit case. A pass cannot prove identity."""
    labels = defaultdict(set)
    for row in rows:
        key, name = row[CID], row["Artist Alpha Sort"].strip()
        require(key.isascii() and key.isdecimal() and name, "Missing or nonnumeric ID or empty label")
        require("|" not in name and "|" not in row["Artist Role"], "Multiple credits")
        labels[key].add(name)
    for key, values in labels.items():
        require(len(values) == 1, f"Stop before grouping: {key} has {len(values)} sort labels")


def experiments():
    early, late, dec = (read(k) for k in ORIGINALS)
    old = index(early)
    require(len(early) == 422 and list(old) == list(index(late)), "June object order")
    require(set(r[CID] for r in early) == FULL, "June IDs")
    for a, b in zip(early, late):
        require(a[CID][:-1] == b[CID] == TOKEN, "Unexpected token")
        require(all(a[k] == b[k] for k in (OID, "Artist Role", "Artist Alpha Sort",
                                           "Artist Display Name")), "Changed grouping input")
    restored = [dict(r, **{CID: old[r[OID]][CID]}) for r in late]
    require(len(dec) == 417 and dec == exact_rows(dec), "December cohort")
    return {"early": early, "late": late, "control": restored, "december": dec}


def full_sources(paths):
    for (name, digest), path in zip(ORIGINALS.items(), paths, strict=True):
        confirm(path, digest)
        tokens = FULL if name == "1205.csv" else {TOKEN}
        extracted, extra = [], []
        with path.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r[CID] in tokens:
                    extracted.append({k: r[k] for k in FIELDS})
                if name == "dec14.csv" and r[OID] == TOKEN:
                    extra.append({k: r[k] for k in FIELDS})
        require(extracted == read(name), f"Source mismatch: {name}")
        if name == "dec14.csv":
            require(extra == read("search.csv"), "Object-number hit")
    print("Verified three complete Met exports and every selected field.")


def study_sources(keys):
    pred, obs = keys / "repair.csv.gz", keys / "observations.json.gz"
    confirm(pred, "b8704f91a460376089623cc34754b52a488c809663c1cff625c739e09de9e6e7")
    confirm(obs, "37315cd1a608d3345ad2f6c2f001f373866abf9a36dd81ff828bdeb5d3cf7f16")
    dec = index(read("dec14.csv"))
    with gzip.open(pred, "rt", encoding="utf-8") as f:
        require([r for r in csv.DictReader(f) if r["object_id"] in dec] == read("proposals.csv"),
                "Proposal selection")
    with gzip.open(obs, "rt", encoding="utf-8") as f:
        known = json.load(f)
    earlier = {r["object_id"]: [[int(r["api_id"]), r["api_label"]]]
               for r in read("api.csv") if r["evidence"] in ("previous", "both")}
    require(earlier == {i: known[i] for i in dec.keys() & known.keys()}, "Earlier API snapshot")
    print("Verified proposals and earlier API records against the original study.")


def verify():
    runs = experiments()
    old, dec = index(runs["early"]), index(runs["december"])
    require(len(old.keys() & dec.keys()) == 410, "Cohort overlap")
    for label, rows in runs.items():
        frequencies = Counter(r[CID] for r in rows)
        print(f"{label}: {len(rows)} rows, {len(frequencies)} keys")
    extra, = read("search.csv")
    require(extra[OID] == TOKEN and extra[CID] == "16168" and extra[OID] not in dec, "Search collision")
    require(len(exact_rows([*dec.values(), extra])) == 417, "Exact field match")
    pred = index(read("proposals.csv"), "object_id")
    api = index(read("api.csv"), "object_id")
    require(pred.keys() == dec.keys() and len(api) == 97, "December evidence coverage")
    require(api.keys() <= (old.keys() & dec.keys()), "API overlap")
    require(set(r["api_id"] for r in api.values()) == FULL, "API identities")
    require(Counter(r["evidence"] for r in api.values()) == {"previous": 18, "both": 7, "retrieved": 72},
            "API provenance")
    for i, r in pred.items():
        proposal = r["candidate_ids_csv_order"]
        require(r["original_token"] == TOKEN and r["basis"] == "anchor" and proposal in FULL, "Proposal")
        if i in old:
            require(old[i][CID] == proposal, f"Historical disagreement: {i}")
        if i in api:
            require(api[i]["api_id"] == proposal, f"API disagreement: {i}")
    print("417 matching tokens + 1 distinct object-number hit. 410 historical matches,")
    print("including 97 API matches. Seven proposals have neither check in this study.")
    try:
        check_key(dec.values())
    except ValueError as err:
        print(f"Expected warning. {err}")
    else:
        raise ValueError("Expected the label check to stop grouping")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exports", type=Path, nargs=3, metavar=("EARLY", "LATE", "DECEMBER"))
    parser.add_argument("--study", type=Path, help="Folder containing repair.csv.gz and observations.json.gz")
    args = parser.parse_args()
    verify()
    if args.exports:
        full_sources(args.exports)
    if args.study:
        study_sources(args.study)
