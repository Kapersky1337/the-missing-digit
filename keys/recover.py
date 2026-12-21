"""Recover ordered Met constituent identifiers from a damaged CSV export.

Zeel Patel. Python 3.10+. No updates to the original catalogue. Read README first.
"""

import csv
import gzip
import hashlib
import html
import json
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SHA = "99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288"
FIELDS = (
    "Artist Display Name",
    "Artist Display Bio",
    "Artist Wikidata URL",
    "Artist ULAN URL",
)
HERE = Path(__file__).resolve().parent


def parse(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError(
            "Use the pinned Met CSV in the README. This patch is snapshot-specific."
        )
    signatures = {}
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for number, row in enumerate(csv.DictReader(f), 1):
            token = row["Constituent ID"].strip()
            if not token and not row["Artist Display Name"].strip():
                continue
            columns = [[s.strip() for s in row[k].split("|")] for k in FIELDS]
            assert len(set(map(len, columns))) == 1 and token.isdecimal()
            order = []
            for n, b, q, u in zip(*columns):
                key = (n, b, q.rstrip("/").split("/")[-1], u.rstrip("/").split("/")[-1])
                order.append(signatures.setdefault(key, len(signatures)))
            groups[tuple(order), token].append(int(row["Object ID"]))
    assert number == 503713
    return list(signatures), [[list(k), t, v] for (k, t), v in groups.items()]


def heldout(rows):
    rng = random.Random(217)
    return [
        i
        for single in (True, False)
        for i in rng.sample(
            sorted(
                v for ids, _, group in rows if (len(ids) == 1) == single for v in group
            ),
            400,
        )
    ]


def normalize(s):
    return " ".join(html.unescape(s).strip().split())


def aligned(ids, token, api, names):
    """Avoid trusting API order. Only accept a unique complete name-and-token match."""
    if len(api) != len(ids) or len(ids) > 40:
        return None
    candidates = [
        [
            j
            for j, (cid, n) in enumerate(api)
            if normalize(names[i][0]) and normalize(names[i][0]) in normalize(n)
        ]
        for i in ids
    ]
    if any(not s or len(s) > 6 for s in candidates):
        return None
    results = set()

    def match(pos, used, s, seq):
        if len(results) > 1:
            return
        if pos == len(ids):
            if s[:-1] == token:
                results.add(seq)
            return
        for j in candidates[pos]:
            if j in used:
                continue
            v = str(api[j][0])
            expanded = s + v
            if pos < len(ids) - 1 and not token.startswith(expanded):
                continue
            match(pos + 1, used | {j}, expanded, seq + (v,))

    match(0, set(), "", ())
    return next(iter(results)) if len(results) == 1 else None


def forced(ids, token, known, prefixes):
    """Find positions with the same digits in every feasible segmentation of the token.

    Last ID loses one digit, so this function never infers a complete final ID.
    """
    if len(ids) > 80:
        return []
    possible = [set() for _ in ids]

    @lru_cache(None)
    def visit(p, j):
        if p == len(ids):
            return j == len(token)
        k, last = ids[p], p == len(ids) - 1
        ok = False
        for n in (4, 5, 6):
            stop = j + n - last
            if stop > len(token):
                break
            v = token[j:stop]
            if v.startswith("0"):
                continue
            if k in prefixes and (v if last else v[:-1]) not in prefixes[k]:
                continue
            if k in known and (known[k][:-1] if last else known[k]) != v:
                continue
            if visit(p + 1, stop):
                possible[p].add(v)
                ok = True
        return ok

    if not visit(0, 0):
        return []
    return [
        (k, next(iter(pool)))
        for k, pool in zip(ids[:-1], possible[:-1])
        if len(pool) == 1
    ]


def infer(names, rows, api):
    test = set(heldout(rows))
    index = {oid: (ids, t) for ids, t, objects in rows for oid in objects}
    assert len(index) == sum(len(v) for _, _, v in rows)
    prefixes = defaultdict(set)
    tokens = defaultdict(set)
    for ids, t, group in rows:
        if len(ids) == 1:
            prefixes[ids[0]].add(t)
            tokens[t].add(names[ids[0]][0])
    anchors = defaultdict(set)
    for oid in sorted(set(api) - test):
        ids, t = index[oid]
        values = aligned(ids, t, api[oid], names)
        if values:
            for k, v in zip(ids, values):
                anchors[k].add(v)
    fixed = {k: next(iter(pool)) for k, pool in anchors.items() if len(pool) == 1}
    # A signature with two or more observed prefixes may cover multiple people.
    blocked = {k for k, v in prefixes.items() if len(v) > 1} | {
        k for k, v in anchors.items() if len(v) > 1
    }
    for k in blocked:
        fixed.pop(k, None)
    known = dict(fixed)
    for _ in range(8):
        implied = defaultdict(set)
        for ids, token, group in rows:
            if len(ids) < 2 or all(i in known for i in ids[:-1]):
                continue
            for k, v in forced(ids, token, known, prefixes):
                if k not in known and k not in blocked:
                    implied[k].add(v)
        before = len(known)
        known.update({k: next(iter(v)) for k, v in implied.items() if len(v) == 1})
        blocked.update(k for k, v in implied.items() if len(v) > 1)
        if len(known) == before:
            break
    patch, status = {}, Counter()
    for ids, token, objects in rows:
        recovered = tuple(known.get(k, "") for k in ids)
        if not all(recovered) or "".join(recovered)[:-1] != token:
            continue
        label = "anchor" if all(k in fixed for k in ids) else "inferred"
        for oid in objects:
            patch[oid] = (token, recovered, label)
        status[label] += len(objects)
    counts = Counter()
    checks = []
    for oid in heldout(rows):
        ids, t = index[oid]
        c = "single" if len(ids) == 1 else "multiple"
        if oid not in api:
            counts[c + "_api_absent"] += 1
            continue
        aligned_ids = aligned(ids, t, api[oid], names)
        if aligned_ids:
            counts[c + "_explained"] += 1
        if oid not in patch:
            verdict = "abstain"
        else:
            proposed = patch[oid][1]
            if aligned_ids:
                verdict = "agree" if aligned_ids == proposed else "disagree"
            elif Counter(proposed) != Counter(str(a[0]) for a in api[oid]):
                verdict = "disagree"
            else:
                verdict = "unordered_only"
        counts[c + "_" + verdict] += 1
        checks.append(
            (
                oid,
                c,
                verdict,
                "|".join(patch[oid][1]) if oid in patch else "",
                "|".join(aligned_ids or []),
                "|".join(str(a[0]) for a in api[oid]),
            )
        )
    summary = dict(
        objects=len(index),
        multiple=sum(len(v) for ids, t, v in rows if len(ids) > 1),
        single_tokens=len(tokens),
        tokens_multiple_names=sum(len(n) > 1 for n in tokens.values()),
        single_rows_with_shared_name_key=sum(
            len(v) for ids, t, v in rows if len(ids) == 1 and len(tokens[t]) > 1
        ),
        api_seeds=len(set(api) - test),
        anchored_signatures=len(fixed),
        signatures=len(names),
        reconstructed=len(patch),
        omitted=len(index) - len(patch),
        basis=dict(status),
        validation=dict(counts),
    )
    return patch, checks, summary


def write(out, names, rows, api):
    out.mkdir(exist_ok=True, parents=True)
    patch, checks, summary = infer(names, rows, api)
    with (out / "holdout.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["object", "group", "result", "candidate", "aligned_api", "raw_api_order"]
        )
        writer.writerows(checks)
    with (
        (out / "repair.csv.gz").open("wb") as f,
        gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as g,
    ):
        g.write(b"object_id,original_token,candidate_ids_csv_order,basis\n")
        for oid, (token, ids, label) in sorted(patch.items()):
            g.write(f"{oid},{token},{'|'.join(ids)},{label}\n".encode())
    print(json.dumps(summary, indent=2))
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 recover.py MetObjects.csv rebuilt")
    with gzip.open(HERE / "observations.json.gz", "rt") as f:
        api = {int(k): v for k, v in json.load(f).items()}
    write(Path(sys.argv[2]), *parse(Path(sys.argv[1])), api)
