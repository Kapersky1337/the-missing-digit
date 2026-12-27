import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { buildSync } from "esbuild";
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
const file = (s) => readFileSync(s, "utf8");
execFileSync(
  "node_modules/.bin/tsc",
  [
    "--noEmit",
    "--strict",
    "--target",
    "ES2022",
    "--module",
    "ESNext",
    "--moduleResolution",
    "bundler",
    "--skipLibCheck",
    "app.ts",
  ],
  { stdio: "inherit" },
);
const css = execFileSync(
  "node_modules/.bin/tailwindcss",
  ["-i", "-", "--minify"],
  {
    encoding: "utf8",
    input:
      '@import "tailwindcss" source(none); @source "./body.html"; @source "./app.ts"; @theme { --font-sans:"DM",sans-serif; --font-serif:"Deck",Georgia,serif; --font-mono:"Mono",monospace; }',
  },
);
const script = buildSync({
  entryPoints: ["app.ts"],
  bundle: true,
  write: false,
  minify: true,
}).outputFiles[0].text;
const table = file("../matches.csv")
  .trim()
  .split("\n")
  .slice(1)
  .map((row) => row.split(",").slice(0, 2).map(Number));
const content = JSON.stringify([
  JSON.parse(file("../index.json")),
  table,
]).replaceAll("<", "\\u003c");
const html = file("body.html")
  .replace("@@css@@", () => fonts + css)
  .replace("@@data@@", () => content)
  .replace("@@js@@", () => script);
writeFileSync("../index.html", html);
