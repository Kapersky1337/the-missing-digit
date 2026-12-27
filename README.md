# The missing digit

**Zeel Patel · December 2026**

[See the interactive investigation](https://kapersky1337.github.io/the-missing-digit/) · [Search the full index](https://kapersky1337.github.io/the-missing-digit/keys/Explore.html)

**[The horse and the silversmith](https://kapersky1337.github.io/the-missing-digit/lookup/)** · In two exports ten hours apart, 22,646 shortened numbers still pass an old directory check. Every one returns a different name. [Replay the joins](lookup/README.md).

In The Metropolitan Museum of Art’s public CSV, Raphael and Rembrandt share the number `16229`. So do eight other artists. The museum’s [Raphael record](https://collectionapi.metmuseum.org/public/collection/v1/objects/437373) ends in 1. Its [Rembrandt record](https://collectionapi.metmuseum.org/public/collection/v1/objects/438379) ends in 7.

![The ten distinct identifiers from 162290 to 162299, with the missing final digit highlighted.](Ten%20artists.png)

[Search the collection offline](keys/Explore.html) · [Check the historical evidence](keys/history/README.md) · [Read the recovery study](keys/README.md) · [Use the command line](CLI.md)

Download the repository and open `keys/Explore.html` in a modern browser. All 304,000 records with credits are embedded. Try object `35` to see a designer and a manufacturer, or `447051` for three credits on one work. Only the links to outside sources need a connection.

[CSV number 16229](https://kapersky1337.github.io/the-missing-digit/keys/Explore.html?csv=16229) covers 417 records. [Object 16229](https://kapersky1337.github.io/the-missing-digit/keys/Explore.html?object=16229) is a separate work by Albert Bierstadt. The search lets you check either field or both.

## A file named for Remington

I ran an open-source grouping tool on these 417 rows. It produced one file named for Frederic Remington. Eight rows named him and 329 named Rembrandt, including qualified credits. [Inspect each object](https://kapersky1337.github.io/the-missing-digit/#file) or [run the comparison on both historical exports](keys/grouping/README.md).

## The evidence

On June 14, 2021, The Met published two exports containing the same 476,014 objects in the same order. A single line reproduces what happened to **all 273,831 populated cells** in the constituent ID field.

```python
later = earlier.replace("|", "")[:-1]
```

The Adams Vase provides a check anyone can repeat. In the [12:05 UTC file](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077), its two credits read `1083|162539`. The [22:20 UTC file](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28) reads `108316253`. [The API lists both complete numbers](https://collectionapi.metmuseum.org/public/collection/v1/objects/35).

The comparison identifies an export transformation. It cannot locate its cause in the museum’s software. The [timeline](keys/history/timeline.csv) follows six examples through 298 revisions. Only the June 14 pair received this exhaustive historical comparison.

## Check an export

The Python package has no runtime dependencies. From this checkout, install with Python 3.11 or later.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
met-csv-guard examples/before.csv
met-csv-guard examples/after.csv --reference examples/before.csv
```

The first command against the examples exits 0. The second exits 1 and flags four objects. Only one would be caught without a reference. That is why a comparison with a trusted release matters. Exit 2 means the check could not run. [See the report fields](CLI.md). For a source-only run, use `python3 keys/guard.py` with the same arguments.

## What can be recovered?

For the [December 14, 2026 snapshot](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a), the reconstruction proposes **289,613 sequences for 304,000 credited objects**. It leaves 14,387 unresolved. Coverage is 95.27%. Accuracy across the entire collection remains unknown.

| Evidence | Objects added | Download |
|---|---:|---|
| API examples and digits preserved in collaborations | 236,693 | [Primary proposals](keys/repair.csv.gz) |
| Matching entries from the earlier 2021 export | 52,920 | [Historical supplement](keys/supplement.csv) |

The tables are disjoint. Join by object ID against the pinned export, check the original token and preserve all names, roles and qualifiers. Keep proposals separate from source fields. An artist may appear as a subject, a publisher or a workshop credit.

On an 800-object development sample withheld from the API examples, 752 combined proposals matched the API IDs, counting repeated IDs and ignoring order. The other 48 were unresolved. A [second check](keys/scores.json) covered 900 additional objects selected in three groups. These samples share artists with the rest of the collection. Read [the methods and limitations](keys/README.md) before using the results.

### A different failure in the same records

An intact ID can still point to the wrong person. The [study of three pairs of brothers](museum/README.md) finds 35 objects where two external links lead to a brother. Seven include both men in the very same record. [The proposed corrections](museum/proposed.csv) preserve the museum’s original descriptions. They have no effect on the live collection.

## Reproduce

After installation, run these checks from the repository root. No network connection is needed.

```sh
python -B -m unittest discover -s tests
(cd keys && python -B -m unittest test_guard test_recovery)
python -B keys/validate.py --self-test
python -B keys/score.py
python -B keys/history/verify.py
(cd museum && python -B -m unittest && python -B audit.py)
```

The [full replay](keys/README.md#run-the-audit) verifies the original file digests before reconstructing the results. The [explorer build](explorer/README.md) regenerates the standalone search page and poster. Keep the Python interpreter’s standard assertion checks enabled.

## Related work

Other projects have documented problems with this field. [Giulia Taurino’s collection analysis](https://giuliataurino.github.io/paa_met_semantic_mapping/docs/semantic-analysis.html) checks where one CSV number appears against different Getty ULAN identities. [Semvia’s Met documentation](https://github.com/SemviaIO/met/blob/542e38759d5c0c551989504992f7a1ba6799ef66/README.md#L83-L97) cautions against using the field as an artist key and discusses multi-artist rows.

This study asks when the final character disappeared, how many rows the transformation explains, and where a candidate link can be recovered. [Compare the two June 14 files](keys/history/README.md) or [inspect the recovery checks](keys/README.md). The historical evidence identifies a change in the published values. It cannot identify the software or people responsible.

## Sources

The [Met Open Access collection](https://github.com/metmuseum/openaccess) supplies the source files, [API](https://metmuseum.github.io/) and public-domain photographs. [Source credits and notices](SOURCES.md) cover these materials, Getty, Wikidata and the explorer’s fonts. This independent study makes no claim of museum endorsement, priority or curatorial acceptance.

## License and support

The [MIT license](LICENSE) covers original code. Data, images and bundled fonts keep their [source licenses and credits](SOURCES.md). The [India field test and next milestones](India.md) describe the proposed year of maintenance. The [funding manifest](funding.json) is a request for support. No funding is implied.
