# Whose signature?

**Zeel Patel · New York · 21 December 2026**  
Independent review of The Metropolitan Museum of Art’s public data

Congress commissioned a Benjamin Franklin medal from Augustus Saint-Gaudens. Augustus passed the work to his younger brother Louis and insisted he sign it himself. Theodore Roosevelt gave a bronze example to The Met in 1906. [The museum tells the story and credits Louis.](https://www.metmuseum.org/art/collection/search/12022)

Follow either artist link [in the public API](https://collectionapi.metmuseum.org/public/collection/v1/objects/12022) and you arrive back at Augustus.

![Benjamin Franklin medal, obverse](art/12022.jpg)

The same thing happens to two kings. Look at the words beneath Wenceslaus Hollar’s portraits of [Charles II](https://www.metmuseum.org/art/collection/search/360641) and [James, Duke of York](https://www.metmuseum.org/art/collection/search/361554). One says CAROLVS. The other says IACOBVS. The sitter links on both lead to Charles.

| Charles, 1649 | James, 1651 |
|---|---|
| ![Charles by Hollar](art/360641.jpg) | ![James by Hollar](art/361554.jpg) |

The shortest proof is a [single family portrait](https://collectionapi.metmuseum.org/public/collection/v1/objects/888265). Charles and James have different names and different internal numbers. Both are listed as sitters. Both link to Charles in two external registries.

## Three changes for review

I checked **35 affected object records** in the live API. Seven include both brothers. Each person has one link to Wikidata and one to Getty’s Union List of Artist Names (ULAN). The 70 link occurrences come from three proposed changes to the underlying identities.

| Met person | Records | Current target | Proposed Wikidata and Getty targets |
|---|---:|---|---|
| Louis St. Gaudens · 3352 | 3 | Augustus Saint-Gaudens | [Q6688118](https://www.wikidata.org/wiki/Q6688118) · [500029481](https://vocab.getty.edu/ulan/500029481) |
| James II · 166332 | 9 | Charles II | [Q126188](https://www.wikidata.org/wiki/Q126188) · [500253666](https://vocab.getty.edu/ulan/500253666) |
| William IV · 166343 | 23 | George IV | [Q130822](https://www.wikidata.org/wiki/Q130822) · [500373195](https://vocab.getty.edu/ulan/500373195) |

[Review every record](proposed.csv) · [Inspect the summary](results.json) · [Check both sets of authority records](evidence/authorities.json)

Preserve names, roles, accessions, attributions and all links on the elder brothers’ entries. The three Louis records also repeat the links in the main artist fields. The counts above exclude those copies. Never replace the old identifiers globally. The same identifiers are correct on [Augustus’s gold coin](https://www.metmuseum.org/art/collection/search/9163).

## Verification

Using [The Met’s December 14 CSV](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a), I screened 503,713 rows for reused Wikidata and ULAN link pairs with different numeric year pairs. That raised 73 leads. Different dates sometimes reflect different cataloguing conventions. I selected three sibling pairs for close examination. These are illustrative cases, with no claim to priority or completeness.

1. The [extract](evidence/groups.csv) includes all 205 distinct objects in the three selected Wikidata groups. Names and year pairs separate the two brothers in each group. The date fields sometimes indicate periods of activity in the wider catalogue. For these six individuals the years match their lifetimes.
2. In each pair, Getty and Wikidata agree on birth and death years, the two distinct Getty identifiers, and the sibling relationship in both directions. These databases cross-reference one another. [The National Park Service](https://www.nps.gov/people/louis-st-gaudens.htm) also documents the Saint-Gaudens brothers. [The Met’s catalogue, entry 50](https://resources.metmuseum.org/resources/metpublications/pdf/Augustus_Saint_Gaudens_in_The_Metropolitan_Museum_of_Art.pdf#page=76), explains the commission.
3. The offline check reproduces 35 matches plus three elder controls using saved [Met API](https://metmuseum.github.io/) responses retrieved December 20 UTC. It matches names, roles, both links and API person IDs. The two lists can have different orders. Both column positions in the review file start at zero. The scan never depends on the CSV’s constituent ID field.
4. A local simulation changes the two URLs on exactly one constituent per record, plus the mirrored artist URLs on Louis’s three works. It rejects stale links and ambiguous identities. Roles remain as recorded, including “Artist” for James on 888151, which deserves separate review. The method checks where identifiers lead. It cannot settle who made or appears in a work.

The public label for the medal already credits Louis. The proposed fix addresses machine-readable references. No change has been made to a museum system and no endorsement is implied.

## Replay

Python 3.11 or later, standard library only. Run in this folder.

```sh
python3 -B audit.py
python3 -B -m unittest -v
```

To repeat the full search, supply the [pinned CSV, 341 MB](https://media.githubusercontent.com/media/metmuseum/openaccess/db75f3399deff7274a286bee74f7eb966af0411a/MetObjects.csv) with `python3 -B audit.py --csv /path/to/MetObjects.csv`. The script checks its SHA-256. For fresh API checks use `--live` (50 public GETs). A changed record, unreachable endpoint or changed authority structure can stop the live comparison. Use `--write` to generate a new `replay/` folder in your current directory. The default comparison runs entirely offline.

## Sources and reuse

[The Metropolitan Museum of Art, New York](https://www.metmuseum.org/hubs/open-access) supplies the public-domain artwork photographs and CC0 collection data. Images retain their original files. Filenames are Met object IDs, with `-back` for reverse views. Full object credits and original image URLs appear in the matching JSON. [Getty ULAN](https://www.getty.edu/research/tools/vocabularies/lod/) and [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) supply the authority facts. The authority extract records its source URLs and Wikidata revisions. The proposed mappings and extracted tables are independent derivatives prepared for review.
