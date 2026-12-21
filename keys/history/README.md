# The day 273,831 cells lost their last digit

**Zeel Patel · Historical check · 21 December 2026**

The Met published two collection files on June 14, 2021, [at 12:05:42 UTC](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077) and [at 22:20:38 UTC](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28). The files contain the same 476,014 object IDs in the same order. In **every one of the 273,831 populated `Constituent ID` cells**, removing the vertical bars and then dropping the last digit from the earlier value reproduces the later value. There are 180,382 single entries and 93,449 lists. The other 202,183 cells stayed empty.

| Met object | Earlier value | Later value |
|---|---|---|
| [10 · Bela Lyon Pratt](https://collectionapi.metmuseum.org/public/collection/v1/objects/10) | 1080 | 108 |
| [34 · Forestville Manufacturing Company](https://collectionapi.metmuseum.org/public/collection/v1/objects/34) | 1082 | 108 |
| [36 · Conrad Henninger](https://collectionapi.metmuseum.org/public/collection/v1/objects/36) | 1085 | 108 |
| [35 · Paulding Farnham and Tiffany & Co.](https://collectionapi.metmuseum.org/public/collection/v1/objects/35) | 1083&#124;162539 | 108316253 |

The earlier file preserves an ID per listed name. [Andrew Lih’s April 2021 crosswalk](https://github.com/fuzheado/metconstituent/blob/e9e4e83b447389e3235c6022e66c0851cac8a45d/MetConstituent.csv) and the Met API provide lookup routes for these numbers. The comparison establishes the transformation, without identifying the internal software responsible. Other fields changed too. A historical ID still needs a match to the present person before reuse.

## How far back it goes

I checked the first 16 KiB of each of the 298 [default-branch file revisions](https://github.com/metmuseum/openaccess/commits/master/MetObjects.csv) through [December 14, 2026](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a). The [timeline](timeline.csv) lists the commit, timestamp, field name, six object values and prefix digest. These dates describe the six examples. Only the two June 14 files received the full comparison.

| First observed release | Field and six examples | Revisions |
|---|---|---:|
| [December 2, 2016](https://github.com/metmuseum/openaccess/commit/41d9478fa115b255dacb96770bfbb7b42c960b79) | Neither spelling present | 206 |
| [September 24, 2020](https://github.com/metmuseum/openaccess/commit/da5d06857531f57268705218f2627b8d46d61118) | `Constiuent ID`, shortened | 21 |
| [February 10, 2021](https://github.com/metmuseum/openaccess/commit/96632a67e3c90a82a631105324423301ee9e5642) | Same spelling, intact | 13 |
| [May 3, 2021](https://github.com/metmuseum/openaccess/commit/a0a4e2195e6b832c86110f1e0edb817a01058d10) | `Constituent ID`, intact | 7 |
| [June 14, 2021, second release](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28) | `Constituent ID`, shortened again | 51 |

## Related work and limits

The [Wikidata property](https://www.wikidata.org/wiki/Property:P10882) and Lih’s crosswalk already document the identifiers. A search of Met Open Access GitHub issue titles, bodies and comments for [constituent](https://github.com/metmuseum/openaccess/issues?q=constituent), the original misspelling and [truncated](https://github.com/metmuseum/openaccess/issues?q=truncated) found no matching report. [Issue 3](https://github.com/metmuseum/openaccess/issues/3) concerns dimensions and medium. [Issue 52](https://github.com/metmuseum/openaccess/issues/52) concerns image filtering. GitHub Discussions was disabled on that repository when checked. No priority claim follows from that search. The contribution here is a dated, row-by-row test of the loss and a historical source for checking proposed repairs.

## Replay

Python 3.11 or later, standard library only. `python3 verify.py` checks the saved timeline. `python3 verify.py --live` re-fetches the 298 pinned prefixes. For the full June comparison, run the following in a scratch folder, setting the path to this script. The download uses about 616 MB.

```sh
python3 /path/to/verify.py --fetch-pair
```

Already have both files? Pass `--pair before.csv after.csv`. The script checks both Git LFS digests, parses strict CSV, checks unique object IDs and count alignment, and stops at the first counterexample. The timeline and figures are derived from [The Met’s CC0 collection data](https://github.com/metmuseum/openaccess).
