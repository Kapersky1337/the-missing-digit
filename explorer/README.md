# Rebuild the offline edition

Opening [the existing explorer](../keys/Explore.html) needs no tooling. For a rebuild use Python 3.11 or later, Node.js 24 with npm, and Google Chrome. The rebuild replaces the generated HTML and poster in your checkout.

From this directory, use the [pinned December CSV](https://media.githubusercontent.com/media/metmuseum/openaccess/db75f3399deff7274a286bee74f7eb966af0411a/MetObjects.csv). A complete set of download commands is in the [research notes](../keys/README.md#run-the-audit).

```sh
npm ci
python3 catalogue.py .. ../keys/MetObjects.csv
npm run build
npm test
```

The Python script checks the CSV hash and builds a compressed index of 304,000 credited objects. The build type-checks the TypeScript, compiles Tailwind, embeds fonts and their notices, and renders the poster. The browser tests exercise all ten digits, search, filtering, pagination and automated accessibility checks at three widths. The local screenshots help inspect any failures. Browser and compression versions can affect the exact output bytes.

For the main page and social image, run `node lead.mjs` after npm ci. The page embeds 417 rows from the [grouping test](../keys/grouping/README.md). The browser check verifies the three counts and tests navigation by touch or mouse and keyboard. It writes local proof screenshots in this directory.
