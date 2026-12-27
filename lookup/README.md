# The horse and the silversmith

**Zeel Patel · December 27, 2026** · [Try the lookup](https://kapersky1337.github.io/the-missing-digit/lookup/)

In ten hours, Han Gan’s number became Myer Myers’s number. His name stayed put. The error in this experiment comes from joining two versions of a directory on numbers that no longer mean the same thing. There is no evidence here of the museum changing the attribution or a visitor seeing a false recommendation.

| Work | June 14, 2021 at 12:05 UTC | June 14 at 22:20 UTC | December 21, 2026 | Credit in all three |
|---|---:|---:|---:|---|
| [39901](https://www.metmuseum.org/art/collection/search/39901) | 11573 | 1157 | 1157 | Han Gan |
| [364](https://www.metmuseum.org/art/collection/search/364) | 1157 | 115 | 115 | Myer Myers |

Compare the [early](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077), [late](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28) and [December](https://github.com/metmuseum/openaccess/commit/45c700be6bf38a0af7974a5edf14e86bb0df6480) exports. The live [horse](https://collectionapi.metmuseum.org/public/collection/v1/objects/39901) and [basket](https://collectionapi.metmuseum.org/public/collection/v1/objects/364) API records returned the original IDs when checked on December 27.

## Two ways to count

1. **Keep the old directory.** Restrict both sides to the 180,382 objects with one original ID. All have matching display name, role, prefix and suffix across the two June files after stripping surrounding whitespace. Build a directory from the earlier rows. Try each later key in it. [22,646 objects](matches.csv) match a different ID. In every case the source name differs from every nonempty display name recorded for the returned ID. There are no blank names among these matches. This involves 4,071 original IDs and 1,347 returned IDs. The search shows the most frequent credit tuple for each, breaking ties and choosing an example object by first appearance. Exact ID links isolate one group. Names, firms, anonymous credits and authority IDs need not be unique individuals.
2. **Group only the later rows.** There are 89,687,754 unordered pairs of different objects sharing a shortened number. Subtract 75,736,112 pairs sharing an original ID. That leaves **13,951,642** cross-ID pairs. To check by hand on [groups.csv](groups.csv), multiply the counts of each pair of distinct full IDs within one short key, once per pair. Add the products. These are possible links under a particular algorithm. They are not a count of affected users.

The [summary](summary.json) also gives a conservative follow-up. Of the 22,646 hits, **21,020** retain the same short key and all four credit fields in December 2026. A looser test that checks only the key and display name retains 21,458. Neither test assumes the 2021 directory remains authoritative. The lower bound on one-answer-per-key errors is the sum, over buckets, of the number of objects outside the largest original-ID group. A tool can do better by using other fields or abstaining.

## Replay

Use Python 3.11 or newer. In a clean folder with replay.py and check_sql.py, run the following. The first command downloads about 1 GB of public CSVs and verifies each digest. The second uses a separate CSV reader and SQLite to reconstruct every match independently and count cross-ID pairs. It must agree on the entire matches file. Compare the four generated files with this folder.

```sh
python3 replay.py --download
python3 check_sql.py
```

To rebuild the interface, run `npm ci`, `npm run build` and `npm test` from source with Node 24 and Chrome installed. The built page never transmits searches. It embeds the affected object IDs and example credits. Image files live beside it.

[Historical context and earlier work](../keys/history/README.md) · [Related grouping experiment](../keys/grouping/README.md) · [Data and image licenses](../SOURCES.md)

Data and both images come from The Metropolitan Museum of Art, New York, under CC0. Han Gan, *Night-Shining White*, Purchase, The Dillon Fund Gift, 1977. Myer Myers, *Basket*, Morris K. Jesup Fund, 1954. The preview combines those images with an original diagram. Code uses the repository MIT license. This independent study is unaffiliated with the museum.
