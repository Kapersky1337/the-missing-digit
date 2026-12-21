# The missing digit

**Zeel Patel · New York · December 2026**

[Search the 304,000 credited objects](Explore.html) · [Check the historical proof](history/README.md) · [View the launch graphic](../Ten%20artists.png)

Rembrandt and Robert Rauschenberg share the number `16229` in [The Met’s December 14 download](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a). Check the museum API and a sixth digit appears. [Rembrandt ends in 7](https://collectionapi.metmuseum.org/public/collection/v1/objects/334627). [Rauschenberg ends in 3](https://collectionapi.metmuseum.org/public/collection/v1/objects/346968). The other eight digits also have claimants.

The clearest evidence comes from two exports published on **June 14, 2021**. Object 35 at [12:05 UTC](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077) had `1083|162539`. By [22:20 UTC](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28), it had `108316253`. Drop the separators and the last digit. This reproduces **273,831 of 273,831** populated cells across the pair. The [298-revision timeline](history/timeline.csv) also shows an earlier spell of the issue on six example objects. The two full files establish the transformation. They cannot tell us which line in the export software caused it.

## What can be restored

The December 2026 release has 503,713 objects. Of its 304,000 rows with artist credits, 199,352 have one credit. Of 10,307 different numbers on those single-credit rows, 6,192 occur with multiple names, affecting 170,809 rows. Some names may be variants for one person. The strongest evidence for distinct people is a collision with different API IDs.

| Evidence used in sequence | Added objects | Cumulative |
|---|---:|---:|
| Every credit matched a stable name, bio and authority-link combination seen in the API | 197,651 | 197,651 |
| At least one ID inferred from complete digits inside other rows | 39,042 | 236,693 |
| Same object and exact same artist display names in 2021, with compatible digits | 51,627 | 288,320 |
| Another 2021 record with the same names, bios and external links, unique IDs and compatible digits | 1,293 | **289,613** |

**95.27% coverage.** The remaining 14,387 rows stay blank. The two data files are disjoint. Join [repair.csv.gz](repair.csv.gz) and [supplement.csv](supplement.csv) to this exact snapshot by `object_id`. Keep the IDs as text, preserve the pipes and verify that the original token matches. Do not overwrite the museum’s numbers or use this as evidence of authorship. A credit can denote a workshop, publisher, cast or source. Consult roles and qualifiers on the object page.

### How the reconstruction works

On [Piping Pan](https://collectionapi.metmuseum.org/public/collection/v1/objects/12023), `33524361` preserves the entire first ID, `3352`, and only the start of `43617`. Other collaborations may put the second artist first, exposing their missing digit. This lets different records supply evidence for each other.

[recover.py](recover.py) aligns the four fields in CSV order, using terminal identifiers for authority links. It starts with 2,250 non-test API objects chosen for coverage, including examples of interest. It accepts a name alignment only if the composite number fits and the ID sequence is unique. In each pass it enumerates feasible splits into four-, five- and six-digit IDs. A nonfinal position can teach the method a new ID only if every feasible split agrees. Conflicting prefixes or anchor IDs block the affected credit. Each output must reproduce the original field exactly. The assumptions on length and stable credit identity can still fail. Running with **no API anchors** gives [199,647 proposals](csv-only.json) and 541 matches in the original test of 800, with 259 abstentions.

The [historical pass](archive.py) runs separately. It found 240,470 present-day records with the same object number and exact artist names as in June 2021. On the 188,705 for which the first method also made a prediction, 188,503 sequences agreed exactly. Of the [202 differences](differences.csv), 93 are reorderings. None of those 202 older sequences reproduces today’s shortened token. Keeping the original patch separate makes the disagreement inspectable.

### What was tested

* **Object holdout.** A seeded random draw of 400 single-credit and 400 multi-credit objects was excluded from API training. The first method returned 637 proposals and abstained 163 times. All 637 matched the API IDs, counting duplicates. The API lists 99 in a different order. A [separate name-based check](validate.py) verified CSV order uniquely for 633. Four orders remain ambiguous. For 163 objects where no credit signature appeared among API seeds, it returned 42 and matched all 42. The archive added 115 matches for **752 of 800**, with 48 abstentions.
* **Frozen follow-up.** I saved [the predictions](frozen.csv) and [digests](frozen.sha256) before collecting those API answers. A random sample of 100 credited objects tagged India, outside the first 3,050 API records, returned 64 matches, rising to 92 with the later archive step. The follow-up also selects one object for each of 400 distinct inferred sequences and 400 distinct anchored sequences outside that India pool. All 400 inferred and all 400 anchored proposals matched the API’s ID multisets. [See the exact counts](scores.json). Only the initial proposals were frozen for this exercise. The historical extension is retrospective.
* **Limitations.** The December CSV was visible throughout. This is a reconstruction of a known export, with repeat artists, related credits and shared source data. The first sample informed development. The second test deliberately overweights distinct sequences. Neither is a blind estimate of catalogue-wide accuracy. No human attribution or museum endorsement follows.

### A separate authority problem

Among credits named Parmigianino with Wikidata Q9348, I found [937 links on 936 objects](parmigianino.csv) pointing to Getty’s [Girolamo Mazzola Bedoli](https://data.getty.edu/vocab/ulan/500029049). Getty gives [Parmigianino](https://data.getty.edu/vocab/ulan/500012615) a different number. Compare [object 333996](https://collectionapi.metmuseum.org/public/collection/v1/objects/333996) with [a Bedoli record](https://collectionapi.metmuseum.org/public/collection/v1/objects/372084). Replacing the number everywhere would damage genuine Bedoli credits. A separate [study of three pairs of brothers](../museum/README.md) documents a similar risk on the Franklin medal and 34 other objects.

## Run the audit

Use Python 3.11 or later with the standard library. The compact outputs, tests and saved API evidence work offline. [observations.json.gz](observations.json.gz) and [fresh.json.gz](fresh.json.gz) contain ID and name pairs in raw API order, keyed by object. To recheck any object use `https://collectionapi.metmuseum.org/public/collection/v1/objects/{objectID}`. Live records can change.

```sh
python3 -B -m unittest test_guard test_recovery
python3 -B validate.py --self-test
python3 -B history/verify.py
python3 -B score.py
```

For a complete replay allow roughly 1 GB for the three source files. Run from the `keys` directory in a copy. The pair command writes before.csv and after.csv. The scripts verify source hashes.

```sh
curl -fL https://media.githubusercontent.com/media/metmuseum/openaccess/db75f3399deff7274a286bee74f7eb966af0411a/MetObjects.csv -o MetObjects.csv
python3 -B history/verify.py --fetch-pair
python3 -B recover.py MetObjects.csv rebuilt
python3 -B validate.py MetObjects.csv
python3 -B audit.py MetObjects.csv rebuilt
python3 -B archive.py before.csv MetObjects.csv rebuilt
python3 -B challenge.py MetObjects.csv | cmp - frozen.csv
cmp supplement.csv rebuilt/supplement.csv
cmp holdout.csv rebuilt/holdout.csv
```

### Prevent a repeat

[guard.py](guard.py) checks new releases locally. Use `python3 guard.py next.csv --reference before.csv`. Exit 0 means it passed these checks. Exit 1 means at least one object needs review. Exit 2 means the input could not be audited. The reference is optional, but a single truncated ID can look valid without it. Keep a known-good snapshot and a small set of artist fixtures. Run the check after CSV serialization, since a database check alone can miss export damage.

The [intact 2021 file](guard-before.json) passed. Comparing the [later file](guard-after.json) to it flagged every populated record. In the [2026 release](guard-now.json) the check flagged 278,970 unique objects. Of these, 104,648 have fewer numeric fields than credits and 240,130 exhibit the exact loss against the old reference. One of these objects, 353982, also has a blank publisher name in a list. These categories overlap. Other differences can reflect a legitimate catalogue update and should be reviewed.

Sources include [The Metropolitan Museum of Art Open Access data](https://github.com/metmuseum/openaccess) and [Collection API](https://metmuseum.github.io/) under CC0. The proposals, tests and interpretations are independent. The [history note](history/README.md) credits prior identifier work. Priority remains unverified.
