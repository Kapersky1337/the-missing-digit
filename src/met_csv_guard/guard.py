"""Release check for The Met's Constituent ID column. Zeel Patel.

Exit 0 for passed checks, 1 for an audit finding and 2 for bad input.
The reference mode compares by object and unchanged display names. Investigate
changes manually. An artist can legitimately acquire a new identifier.
"""

import argparse
import csv
import json
import sys
from importlib import metadata
from collections import Counter
from pathlib import Path


def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src, strict=True)
        header = next(reader, [])
        accepted = [
            name for name in ("Constituent ID", "Constiuent ID") if name in header
        ]
        if len(accepted) != 1 or len(set(header)) != len(header):
            raise ValueError("Missing or ambiguous header.")
        cols = [
            header.index(name)
            for name in ("Object ID", "Artist Display Name", accepted[0])
        ]
        seen = set()
        for line in reader:
            if len(line) != len(header):
                raise ValueError(f"Unexpected field count near line {reader.line_num}")
            oid, names, token = (line[k].strip() for k in cols)
            if not oid.isascii() or not oid.isdecimal() or oid in seen:
                raise ValueError(f"Invalid or duplicate Object ID {oid}")
            seen.add(oid)
            yield oid, names, token
        if not seen:
            raise ValueError("No data rows.")


def credit_issues(names, token):
    if bool(token) != bool(names):
        return ["one_field_missing"]
    if not token:
        return []
    ids = token.split("|")
    credits = names.split("|")
    flags = []
    if not all(i.isascii() and i.isdecimal() and i.strip("0") for i in ids):
        flags.append("invalid_id")
    if not all(name.strip() for name in credits):
        flags.append("blank_credit")
    if len(ids) != len(credits):
        flags.append("different_credit_counts")
    return flags


def audit(candidate: Path, reference: Path | None = None) -> dict:
    """Audit a local CSV. Raise ValueError for unusable input or reference."""
    baseline = {}
    if reference:
        for oid, names, token in rows(reference):
            if credit_issues(names, token):
                raise ValueError(f"Invalid reference credits on object {oid}.")
            if token:
                baseline[oid] = (names, token)
    counts = Counter()
    examples = {}
    for oid, names, token in rows(candidate):
        counts["objects"] += 1
        if names or token:
            counts["credits_present"] += 1
        flags = credit_issues(names, token)
        if oid in baseline and names == baseline[oid][0]:
            counts["comparable"] += 1
            before = baseline[oid][1]
            if token != before:
                if token == before.replace("|", "")[:-1]:
                    flags.append("exact_digit_loss")
                else:
                    counts["other_changes_for_review"] += 1
        if flags:
            counts["objects_flagged"] += 1
        for issue in flags:
            counts[issue] += 1
            if len(examples.setdefault(issue, [])) < 5:
                examples[issue].append(oid)
    if not counts["credits_present"]:
        raise ValueError("No credits to audit.")
    if reference and not counts["comparable"]:
        raise ValueError("No matching credits for reference.")
    return dict(counts=counts, examples=examples, passed=not counts["objects_flagged"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    try:
        version = metadata.version("met-csv-guard")
    except metadata.PackageNotFoundError:
        version = "source checkout"
    p.add_argument("--version", action="version", version=f"%(prog)s {version}")
    p.add_argument("candidate", type=Path, help="MetObjects.csv export to audit")
    p.add_argument("--reference", type=Path, help="Earlier export with intact IDs")
    args = p.parse_args()
    try:
        result = audit(args.candidate, args.reference)
        print(json.dumps(result, indent=2))
        return 0 if result["passed"] else 1
    except (ValueError, csv.Error, OSError) as exc:
        print(f"Audit unavailable. {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
