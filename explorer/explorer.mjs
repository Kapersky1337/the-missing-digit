import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { buildSync } from "esbuild";
const root = process.argv[2] ?? "..";
import { font } from "./fonts.mjs";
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
    "explore.ts",
  ],
  { stdio: "inherit" },
);
const css = execFileSync(
  "node_modules/.bin/tailwindcss",
  ["-i", "-", "--minify"],
  {
    input:
      '@import "tailwindcss" source(none); @source "./explore.html"; @source "./explore.ts"; @theme { --font-sans: "DM",sans-serif; --font-serif: "Deck",Georgia,serif; --font-mono:"Mono",monospace; }',
    encoding: "utf8",
  },
);
const js = buildSync({
  entryPoints: ["explore.ts"],
  bundle: true,
  write: false,
  minify: true,
}).outputFiles[0].text;
writeFileSync(
  root + "/keys/Explore.html",
  readFileSync("explore.html", "utf8")
    .replace("@@STYLES@@", () => font + css)
    .replace("@@DB@@", () => readFileSync("names.gz").toString("base64"))
    .replace("@@JS@@", () => js),
);
