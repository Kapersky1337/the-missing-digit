# Sources and reuse

The analyses, proposals and visualizations are independent derivatives by Zeel Patel. No source institution has endorsed these results. The dates below identify the collection snapshots used for research.

## Metropolitan Museum of Art, New York

* [December 14, 2026 export](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a). The compressed repair file, archive supplement, tests and explorer refer to this specific CSV.
* [June 14, 2021, first export](https://github.com/metmuseum/openaccess/commit/117ac604063d2ec5beef39bff30f5da588f87077) and [second export](https://github.com/metmuseum/openaccess/commit/26f972959e9555e6eb6ce6a7d8109af23eb56a28). The four-row examples retain three columns from those two releases. The [timeline](keys/history/timeline.csv) identifies all other revisions.
* [Collection API](https://metmuseum.github.io/). The two compressed observation files retain public object and constituent IDs and names. The [authority study](museum/README.md) includes selected public API responses. Its photographs are unmodified public-domain images. The base filename is the Met object ID. Each matching evidence JSON carries the original credit line and image source.
* The museum publishes these data and qualifying images under [CC0](https://www.metmuseum.org/hubs/open-access). See [the original data license](notices/met-CC0.txt). Credit for this material belongs to The Metropolitan Museum of Art, New York. Its name and marks remain subject to the museum’s [terms](https://www.metmuseum.org/policies/terms-and-conditions).

## Authority records

[Getty’s Union List of Artist Names](https://www.getty.edu/research/tools/vocabularies/lod/) and [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) supply the identity evidence. The [six-person extract](museum/evidence/authorities.json) records original source URLs and Wikidata revision IDs. [Andrew Lih’s earlier crosswalk](https://github.com/fuzheado/metconstituent/tree/e9e4e83b447389e3235c6022e66c0851cac8a45d) provides historical context.

## Display assets

The offline explorer embeds [DM Sans](notices/dm-sans-OFL.txt), [Instrument Serif](notices/instrument-serif-OFL.txt) and [IBM Plex Mono](notices/ibm-plex-mono-OFL.txt) under the SIL Open Font License. [Tailwind CSS](notices/tailwindcss-MIT.txt) supplies its compiled styles. Dependency versions appear in the [build lockfile](explorer/package-lock.json).

The comparison uses two CC0 images from The Metropolitan Museum of Art, New York. The credits are [Workshop (?) of Raphael, Giuliano de’ Medici](https://www.metmuseum.org/art/collection/search/437373) and [Style of Rembrandt, Young Woman with a Red Necklace](https://www.metmuseum.org/art/collection/search/438379). The comparison concerns identifiers. It preserves the qualifications on both works.
