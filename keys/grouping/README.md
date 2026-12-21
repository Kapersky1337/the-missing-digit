# Ten files become one

**Zeel Patel · Reproduced 21 December 2026 UTC**

A file named `16229_remington_frederic.csv` contained 417 rows. Eight named Frederic Remington. The artist display field on 329 others named Rembrandt. The original credits were still inside. The filename was a poor guide to what the file held.

I produced that file locally by running an existing [public artist-grouping operation](https://github.com/kjrocker/metropolitian-cli/blob/5f53071322a23d8e207fb52f3d136b2a92f5e014/src/operations/chunk/artist.py#L106-L130) on **every row whose Constituent ID was exactly `16229`** in [The Met’s 14 December 2026 CSV](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a). The operation groups single-credit rows by that column and takes the file’s name from the first row. This is a local reproduction. I found no evidence that someone else published this file or relied on it.

## Change one field

The Met released two exports on 14 June 2021. I ran the same operation on the same 422 objects in the same order, using the source fields from each export. The historical and December cohorts differ.

![For 422 identical object IDs, ten groups collapse to one and return to ten when only the identifier is restored.](grouping.svg)

| Input to the replay | Distinct keys | Files produced |
|---|---:|---:|
| [12:05:42 UTC export](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077) · IDs 162290–162299 | 10 | 10 |
| [22:20:38 UTC export](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28) · ID 16229 | 1 | 1 |
| Experimental control · later rows with only the earlier IDs restored by object number | 10 | 10 |

The display names, sort names and roles agree across the two releases. Some unrelated fields changed. Restoring **only** the ID field in the later extract brought back every original filename, group membership and within-file row order. The [run log](replay.txt) lists each group. This test uses software from [10 November 2025](https://github.com/kjrocker/metropolitian-cli/commit/5f53071322a23d8e207fb52f3d136b2a92f5e014) to compare historical inputs.

## Check the names against the museum

| Object | Credit | API ID | December token |
|---|---|---:|---:|
| [11861 · On the Head-Waters](https://collectionapi.metmuseum.org/public/collection/v1/objects/11861) | Frederic Remington | 162299 | 16229 |
| [334627 · St. Jerome Reading](https://collectionapi.metmuseum.org/public/collection/v1/objects/334627) | Rembrandt | 162297 | 16229 |
| [346968 · Homage to Frederick Kiesler](https://collectionapi.metmuseum.org/public/collection/v1/objects/346968) | Robert Rauschenberg | 162293 | 16229 |

These are catalogue credits. The 329 count combines two display-name forms, including qualified credits such as [*Style of Rembrandt*](https://collectionapi.metmuseum.org/public/collection/v1/objects/437403). The December extract keeps the original role, prefix and suffix.

- **417** rows have the exact token. Compare the [417 matches on the artist field](https://kapersky1337.github.io/the-missing-digit/keys/Explore.html?csv=16229) with [object 16229](https://kapersky1337.github.io/the-missing-digit/keys/Explore.html?object=16229), an Albert Bierstadt sketch with token `16168`. Searching both fields gives 418 results.
- **410** of the 417 [ID proposals](data/proposals.csv) agree with an earlier complete ID on the same object. One display name, on object 437412, changed between those dates. The check joins on object number.
- **97** of those 410 are also covered by [direct API observations](data/api.csv) spanning all ten IDs. The 97 comprise 25 in the [earlier study](https://github.com/Kapersky1337/the-missing-digit/blob/18717cb7985bc91366c787ae2deb0fcd3aa26ee0/keys/observations.json.gz) and 79 retrieved on 21 December 2026 from 09:16:19 to 09:16:36 UTC, with seven overlaps. All 97 agree. Collection stopped after HTTP 403 responses. The sample includes previously known examples and cannot estimate accuracy.
- **Seven** proposals have neither check here. No inferred ID was used to produce the historical groups or the December file.

## Reproduce

Run `python3 check.py` and `python3 test_check.py` here with Python 3.11 or later. These offline checks verify the pinned extracts, distinguish the two numeric fields, and exercise a defensive check. `check_key` stops when one token has multiple sort labels. It flags 12 labels here. Spelling variants can trigger the same warning, and identical labels cannot prove identity.

To replay the external operation separately, use Python 3.13 or later in a disposable environment. The commands below fetch just three public modules. [replay.py](replay.py) checks their SHA-256 hashes before importing them in a temporary directory. No external code is bundled. The script compares filenames, memberships and preserved row fields, then removes the temporary outputs. The tested environment used Python 3.14.7 and pandas 3.1.2.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pandas==3.1.2
base=https://raw.githubusercontent.com/kjrocker/metropolitian-cli/5f53071322a23d8e207fb52f3d136b2a92f5e014
scratch=$(mktemp -d)
for script in src/core/config.py src/operations/base.py src/operations/chunk/artist.py
do
  mkdir -p "$scratch/$(dirname "$script")"
  curl -fsSL "$base/$script" -o "$scratch/$script"
done
.venv/bin/python -I -B replay.py "$scratch"
```

For the complete sources, run `python3 check.py --exports EARLY.csv LATE.csv DECEMBER.csv` with the three unmodified Met downloads in chronological order. Add `--study PATH_TO_KEYS` to compare against the [original study files](https://github.com/Kapersky1337/the-missing-digit/tree/18717cb7985bc91366c787ae2deb0fcd3aa26ee0/keys). [check.py](check.py) pins the full-file digests. The [early](data/1205.csv), [late](data/2220.csv), [December](data/dec14.csv) and [extra search](data/search.csv) extracts retain eight original fields in source order. Fresh API rows record retrieval time and raw-response SHA-256. Earlier-only observations leave these two fields blank. The observations file contains selected facts, so its own digest is separate from the response digests.

Collection metadata from The Metropolitan Museum of Art, New York, via [Open Access](https://www.metmuseum.org/hubs/open-access) and the [Collection API](https://metmuseum.github.io/), under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Grouping experiment, checks and diagram by Zeel Patel.
