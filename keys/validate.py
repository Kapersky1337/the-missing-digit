"""Independently validate the Met repair candidates against frozen API observations.

Use Python 3.10+. Comparison uses no damaged constituent tokens, API order hints
or alignment results from recover.py. The two disjointness slices are relative
to the other API objects. All Met CSV metadata was visible during recovery.
"""

import argparse
import csv
import gzip
import hashlib
import html
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288"
FIELDS = (
    "Artist Display Name",
    "Artist Display Bio",
    "Artist Wikidata URL",
    "Artist ULAN URL",
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def clean(name):
    return " ".join(html.unescape(name).split())


def name_order(names, api):
    """Find a perfect matching. Test uniqueness of the resulting ID sequence.

    When a constituent ID appears twice, swapping indistinguishable copies does
    not count as a second sequence. No digit rule or candidate enters the graph.
    """
    if not names or len(names) != len(api):
        return "unmatched", None
    ids = [str(cid) for cid, _ in api]
    labels = [clean(n) for _, n in api]
    edges = [
        [j for j, b in enumerate(labels) if a and a in b] for a in map(clean, names)
    ]

    def match(forbidden=None):
        owner = {}

        def augment(i, seen):
            for j in edges[i]:
                if j in seen or forbidden == (i, ids[j]):
                    continue
                seen.add(j)
                if j not in owner or augment(owner[j], seen):
                    owner[j] = i
                    return True
            return False

        if not all(augment(i, set()) for i in range(len(names))):
            return None
        return tuple(ids[j] for j in sorted(owner, key=owner.get))

    first = match()
    if first is None:
        return "unmatched", None
    # Every different ID sequence changes at least one of these assignments.
    for i, cid in enumerate(first):
        if any(ids[j] != cid for j in edges[i]) and match((i, cid)) is not None:
            return "ambiguous", None
    return "unique", first


def sample(path, observed):
    with path.open("rb") as source:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    require(
        digest.hexdigest() == DIGEST, "Expected the pinned MetObjects.csv snapshot."
    )
    pools = {"single": [], "multiple": []}
    signatures = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        header = next(rows)
        oi = header.index("Object ID")
        columns = [header.index(k) for k in FIELDS]
        for row in rows:
            display = row[columns[0]]
            if not display.strip():
                continue
            oid = int(row[oi])
            pools["multiple" if "|" in display else "single"].append(oid)
            if oid in observed:
                attrs = [[s.strip() for s in row[c].split("|")] for c in columns]
                signatures[oid] = tuple(
                    (
                        name,
                        bio,
                        q.rstrip("/").split("/")[-1],
                        u.rstrip("/").split("/")[-1],
                    )
                    for name, bio, q, u in zip(*attrs, strict=True)
                )
    sizes = {k: len(v) for k, v in pools.items()}
    require(
        sizes == {"single": 199352, "multiple": 104648},
        f"Unexpected populations {sizes}",
    )
    require(
        set(signatures) == set(observed),
        "Missing source metadata for observed objects.",
    )
    rng = random.Random(217)
    return {
        oid: group
        for group, pool in pools.items()
        for oid in rng.sample(sorted(pool), 400)
    }, signatures


def validate(path, directory):
    with gzip.open(directory / "observations.json.gz", "rt", encoding="utf-8") as f:
        api = {int(k): v for k, v in json.load(f).items()}
    test, keys = sample(path, api)
    seeds = set(api) - set(test)
    seed_groups = {keys[i] for i in seeds}
    seed_credits = {credit for i in seeds for credit in keys[i]}
    guesses = {}
    with gzip.open(
        directory / "repair.csv.gz", "rt", encoding="utf-8", newline=""
    ) as f:
        for row in csv.DictReader(f):
            oid = int(row["object_id"])
            if oid in test:
                require(oid not in guesses, f"Repeated candidate for {oid}")
                guesses[oid] = tuple(row["candidate_ids_csv_order"].split("|"))
    buckets = {
        s: Counter()
        for s in (
            "all",
            "single",
            "multiple",
            "sequence_unseen_in_seeds",
            "every_credit_unseen_in_seeds",
        )
    }
    ambiguous = []
    failures = []
    for oid, group in test.items():
        groups = ["all", group]
        counts = Counter(sampled=1)
        if oid not in api:
            counts["missing_api"] += 1
        else:
            if keys[oid] not in seed_groups:
                groups.append("sequence_unseen_in_seeds")
            if seed_credits.isdisjoint(keys[oid]):
                groups.append("every_credit_unseen_in_seeds")
            if oid not in guesses:
                counts["abstained"] += 1
            else:
                counts["proposed"] += 1
                raw = tuple(str(cid) for cid, _ in api[oid])
                proposal = guesses[oid]
                if Counter(raw) != Counter(proposal):
                    counts["multiset_mismatches"] += 1
                    failures.append(oid)
                else:
                    counts["multiset_matches"] += 1
                    counts[
                        "same_raw_order" if raw == proposal else "different_raw_order"
                    ] += 1
                status, order = name_order([k[0] for k in keys[oid]], api[oid])
                if status == "unique":
                    if order == proposal:
                        counts["unique_name_order_matches"] += 1
                    else:
                        counts["unique_name_order_mismatches"] += 1
                        failures.append(oid)
                else:
                    counts[status + "_name_order"] += 1
                    if status == "ambiguous":
                        ambiguous.append(oid)
        for k in groups:
            buckets[k].update(counts)
    return {
        "api_seed_objects": len(seeds),
        "counts": buckets,
        "ambiguous_objects": sorted(ambiguous),
        "mismatching_objects": sorted(set(failures)),
    }


def self_test():
    cases = [
        (["A", "B"], [[2, "B"], [1, "A"]], ("unique", ("1", "2"))),
        (
            ["Milgrim", "Miss Milgrim"],
            [[4, "Miss Milgrim"], [5, "Milgrim"]],
            ("unique", ("5", "4")),
        ),
        (["A", "A"], [[1, "A"], [2, "A"]], ("ambiguous", None)),
        (["A", "A"], [[1, "A"], [1, "A"]], ("unique", ("1", "1"))),
        (["A & B"], [[4, "(a) A &amp;   B"]], ("unique", ("4",))),
        (["A", "A"], [[1, "A"], [2, "B"]], ("unmatched", None)),
        (["A"], [], ("unmatched", None)),
        ([""], [[1, "A"]], ("unmatched", None)),
    ]
    for names, api, expected in cases:
        require(
            name_order(names, api) == expected, f"Check failed for {names!r}, {api!r}"
        )
    print(f"{len(cases)} matching tests passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path)
    parser.add_argument(
        "--directory",
        type=Path,
        default=HERE,
        help="Folder holding observations.json.gz and repair.csv.gz",
    )
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.csv:
        parser.error("Supply the pinned MetObjects.csv or use --self-test.")
    try:
        report = validate(args.csv, args.directory)
    except (ValueError, KeyError, IndexError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(
        bool(report["mismatching_objects"] or report["counts"]["all"]["missing_api"])
    )


if __name__ == "__main__":
    sys.exit(main())
