"""Whose signature? A read-only cross-check for The Met's public data. Zeel Patel."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent
DATA = BASE / "evidence"
MET = "https://collectionapi.metmuseum.org/public/collection/v1/objects/"
REVISION = "db75f3399deff7274a286bee74f7eb966af0411a"
CSV_URL = f"https://media.githubusercontent.com/media/metmuseum/openaccess/{REVISION}/MetObjects.csv"
DIGEST = "99d96fda7b978afd491516022bc4ad7f1e8d8ccf2620ebdf7827457071a1d288"
WIKI = "https://www.wikidata.org/wiki/"
GETTY = "http://vocab.getty.edu/page/ulan/"
FIELDS = ("Artist Display Name", "Artist Role", "Artist Wikidata URL", "Artist ULAN URL",
          "Artist Begin Date", "Artist End Date")
COLUMNS = ("object", "csv_slot", "name", "role", "wikidata", "ulan", "birth", "death")

# Explicit, reviewable hypotheses. Authority data must confirm both directions.
# The two Met person IDs are taken from the API, never from the CSV.
PAIRS = [
    ("Q770625", "Q6688118", 162366, 3352, 9163, 12022),
    ("Q122553", "Q126188", 69348, 166332, 360641, 361554),
    ("Q130586", "Q130822", 166342, 166343, 391905, 736671),
]
NAMES = {
    3352: {"Louis St. Gaudens"},
    166332: {"James II, King of England, Scotland and Ireland", "James, Duke of York"},
    166343: {"William IV, King of the United Kingdom of Great Britain and Ireland",
             "William, Duke of Clarence and St. Andrews", "Prince William"},
}


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def retrieve(url):
    request = Request(url, headers={"User-Agent": "MetCSVGuard/0.1.0 (Zeel Patel collection audit)"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def authorities(load):
    """Keep only fields needed for reproducible checks, including source revisions."""
    result = {}
    for older, younger, *_ in PAIRS:
        for q in (older, younger):
            q_url = f"{WIKI}Special:EntityData/{q}.json"
            wd = load(q, q_url)["entities"][q]

            def values(prop):
                return [a["mainsnak"]["datavalue"]["value"] for a in wd["claims"][prop]
                        if a["rank"] != "deprecated" and "datavalue" in a["mainsnak"]]

            u, = values("P245")
            u_url = f"https://vocab.getty.edu/ulan/{u}.json"
            getty = load(u, u_url)
            require(getty["id"].endswith("/" + u), f"Unexpected Getty record for {q}")
            result[q] = {
                "label": wd["labels"]["en"]["value"],
                "revision": wd["lastrevid"], "wikidataSource": q_url, "ulan": u,
                "years": [values(field)[0]["time"][1:5] for field in ("P569", "P570")],
                "siblings": sorted(v["id"] for v in values("P3373")),
                "gettyLabel": getty["_label"], "gettySource": u_url,
                "gettyYears": [getty[k]["timespan"]["begin_of_the_begin"][:4]
                               for k in ("born", "died")],
                "gettySiblings": sorted(person["id"].split("/")[-1]
                    for relation in getty["attributed_by"]
                    if relation["assigned_property"] == "gvp:ulan1501_sibling_of"
                    for person in relation["assigned"]),
            }
    return result


def full_scan(path):
    """Rebuild the three complete CSV groups. Discover other leads, never auto-fix them."""
    with path.open("rb") as source:
        sha = hashlib.file_digest(source, "sha256").hexdigest()
    require(sha == DIGEST, f"Different CSV snapshot: {sha}. See README for the pinned file.")
    targets = {WIKI + pair[0] for pair in PAIRS}
    rows = []
    dates = defaultdict(set)
    count = skipped = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for record in csv.DictReader(f):
            count += 1
            if not record["Artist Wikidata URL"]:
                continue
            columns = [record[k].split("|") for k in FIELDS]
            if len(set(map(len, columns))) != 1:
                require(targets.isdisjoint(columns[2]), "Unaligned fields in selected group")
                skipped += 1
                continue
            for slot, parts in enumerate(zip(*columns)):
                name, role, q, u, born, died = (s.strip() for s in parts)
                if q.startswith(WIKI + "Q") and u.startswith(GETTY) and born.isdigit() and died.isdigit():
                    dates[(q, u)].add((born, died))
                if q in targets:
                    values = [record["Object ID"], str(slot), name, role, q, u, born, died]
                    rows.append(dict(zip(COLUMNS, values)))
    flagged = {pair for pair, lifetimes in dates.items() if len(lifetimes) > 1}
    require(targets.issubset({q for q, _ in flagged}), "A selected pair no longer appears")
    print(f"CSV: {count:,} objects, {skipped:,} unaligned rows with Wikidata data skipped. "
          f"{len(flagged):,} link pairs have multiple numeric year pairs. These are leads only.")
    return sorted(rows, key=lambda s: (int(s["object"]), int(s["csv_slot"])))


def verify_pair(auth, older, younger):
    for a, b in ((older, younger), (younger, older)):
        require(auth[a]["years"] == auth[a]["gettyYears"], f"Years disagree for {a}")
        require(b in auth[a]["siblings"], f"Wikidata does not confirm {a} and {b}")
        require(auth[b]["ulan"] in auth[a]["gettySiblings"], f"Getty does not confirm {a} and {b}")
    require(auth[older]["years"] != auth[younger]["years"] and
            auth[older]["ulan"] != auth[younger]["ulan"], "Indistinct people")


def match(d, row, person):
    """Find the correct person even when API and CSV orders differ."""
    require(str(d["objectID"]) == row["object"], "Wrong object")
    hits = [(i, c) for i, c in enumerate(d["constituents"] or [])
            if c["constituentID"] == person and c["role"] == row["role"]
            and c["name"] in {row["name"], "Portrait of " + row["name"]}]
    require(len(hits) == 1, f"Missing or ambiguous match on {d['objectID']} for {person}")
    idx, c = hits[0]
    require(c["constituentWikidata_URL"] == row["wikidata"] and
            c["constituentULAN_URL"] == row["ulan"], f"Links changed on {d['objectID']}")
    return idx


def proposed_copy(d, entry):
    """Simulate a strictly scoped patch in memory. Never update any external record."""
    require(d["objectID"] == entry["object"] and d["accessionNumber"] == entry["accession"],
            "Object or accession has changed")
    new = deepcopy(d)
    person = new["constituents"][entry["api_slot"]]
    require(person["constituentID"] == entry["person"] and person["name"] == entry["name"]
            and person["role"] == entry["role"], "Constituent changed")
    def replace(target, wk, ul):
        require(target[wk] == WIKI + entry["from_wikidata"] and
                target[ul] == GETTY + entry["from_ulan"], "Link pair already changed")
        target[wk] = WIKI + entry["to_wikidata"]
        target[ul] = GETTY + entry["to_ulan"]
    replace(person, "constituentWikidata_URL", "constituentULAN_URL")
    if entry["artist_mirror"]:
        require(new["artistDisplayName"] == entry["name"] and
                new["artistRole"] == entry["role"], "Main artist changed")
        replace(new, "artistWikidata_URL", "artistULAN_URL")
    return new


def audit(rows, auth, load):
    cases, families = [], []
    for older, younger, elder_id, junior_id, control, example in PAIRS:
        verify_pair(auth, older, younger)
        old, young = auth[older], auth[younger]
        group = [r for r in rows if r["wikidata"] == WIKI + older]
        years = lambda r: [r["birth"], r["death"]]
        require(all(r["ulan"] == GETTY + old["ulan"] and years(r) in
                    [old["years"], young["years"]] for r in group), "Unexpected person")
        senior = {int(r["object"]): r for r in group if years(r) == old["years"]}
        junior = {int(r["object"]): r for r in group if years(r) == young["years"]}
        require(len(group) == len(senior) + len(junior), "Repeated person needs review")
        match(load(control), senior[control], elder_id)
        joint = sorted(senior.keys() & junior.keys())
        for obj, row in junior.items():
            require(row["name"] in NAMES[junior_id], f"Unreviewed name on {obj}")
            d = load(obj)
            idx = match(d, row, junior_id)
            who = d["constituents"][idx]
            entry = {
                "object": obj, "accession": d["accessionNumber"], "person": junior_id,
                "api_slot": idx, "csv_slot": int(row["csv_slot"]), "name": who["name"],
                "role": who["role"], "from_wikidata": older, "to_wikidata": younger,
                "from_ulan": old["ulan"], "to_ulan": young["ulan"],
                "both_present": obj in senior, "artist_mirror": junior_id == 3352,
                "api": MET + str(obj), "catalogue": d["objectURL"], "title": d["title"],
            }
            copy = proposed_copy(d, entry)
            if obj in senior:
                kept = match(copy, senior[obj], elder_id)
                require(kept != idx, f"Siblings collapsed on {obj}")
            cases.append(entry)
        families.append({
            "older": old["label"], "younger": young["label"], "person": junior_id,
            "from": [older, old["ulan"]], "to": [younger, young["ulan"]],
            "affected": len(junior), "both": joint, "control": control, "example": example,
            "olderArt": f"art/{control}.jpg", "youngerArt": f"art/{example}.jpg",
        })
    require(len({e["object"] for e in cases}) == len(cases), "Overlapping families")
    result = {
        "title": "Whose signature?", "author": "Zeel Patel",
        "snapshot": REVISION, "csvObjectsInThreeGroups": len({r["object"] for r in rows}),
        "affected": len(cases), "links": 2 * len(cases),
        "both": sum(e["both_present"] for e in cases),
        "artistMirrors": sum(e["artist_mirror"] for e in cases),
        "roles": dict(Counter(e["role"] for e in cases)), "families": families,
    }
    return result, cases


def tabulate(rows):
    f = io.StringIO(newline="")
    out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return f.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", type=Path, help="Re-extract all rows from the pinned MetObjects.csv")
    p.add_argument("--live", action="store_true", help="Recheck 38 Met and 12 authority records")
    p.add_argument("--write", action="store_true", help="Write derived results into a NEW directory")
    args = p.parse_args()
    rows = list(csv.DictReader((DATA / "groups.csv").read_text().splitlines()))
    if args.csv:
        require(full_scan(args.csv) == rows, "CSV extract differs")
    auth = json.loads((DATA / "authorities.json").read_text())
    if args.live:
        auth = authorities(lambda _, url: retrieve(url))
    cache = {}
    def load(obj):
        if obj not in cache:
            cache[obj] = (retrieve(MET + str(obj)) if args.live else
                          json.loads((DATA / f"{obj}.json").read_text()))
        return cache[obj]
    result, cases = audit(rows, auth, load)
    outputs = {"proposed.csv": tabulate(cases), "results.json": json.dumps(
        result, indent=2, ensure_ascii=False) + "\n"}
    if args.write:
        Path("replay").mkdir()
    for name, content in outputs.items():
        if args.write:
            (Path("replay") / name).write_text(content, encoding="utf-8")
        else:
            require(content == (BASE / name).read_text(encoding="utf-8"), f"{name} differs")
    print(f"{len(cache)} API records checked. {result['affected']} proposals, "
          f"{result['both']} objects include both brothers. No remote changes.")


if __name__ == "__main__":
    main()
