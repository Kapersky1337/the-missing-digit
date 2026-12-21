import { readFileSync } from "node:fs";
const b64 = (f) => readFileSync(f).toString("base64");
const fonts = [
  [
    "DM",
    "@fontsource-variable/dm-sans/files/dm-sans-latin-wght-normal",
    "100 900",
  ],
  [
    "Deck",
    "@fontsource/instrument-serif/files/instrument-serif-latin-400-normal",
    "400",
  ],
  [
    "Deck",
    "@fontsource/instrument-serif/files/instrument-serif-latin-400-italic",
    "400",
    "italic",
  ],
  [
    "Mono",
    "@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal",
    "400",
  ],
]
  .map(
    ([name, f, w, s]) =>
      "@font-face{font-family:" +
      name +
      ";font-weight:" +
      w +
      ";font-style:" +
      (s || "normal") +
      ";font-display:swap;src:url(data:font/woff2;base64," +
      b64("node_modules/" + f + ".woff2") +
      ') format("woff2")}',
  )
  .join("\n");
const notices = [
  "@fontsource-variable/dm-sans",
  "@fontsource/instrument-serif",
  "@fontsource/ibm-plex-mono",
]
  .map(
    (name) =>
      name + "\n" + readFileSync("node_modules/" + name + "/LICENSE", "utf8"),
  )
  .join("\n");
export const font = "\n      "+fonts+"/*! Font licenses\n"+notices+"*/\n";
