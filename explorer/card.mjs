import { chromium } from "playwright";
import { execFileSync } from "node:child_process";
const root = process.argv[2] ?? "..";
import { font } from "./fonts.mjs";
const people = [
  "Pierre Ranson",
  "Raphael",
  "Armand-Albert Rateau",
  "Robert Rauschenberg",
  "Charles Ray",
  "Odilon Redon",
  "Ad Reinhardt",
  "Rembrandt",
  "Seymour Remenick",
  "Frederic Remington",
];
const page = `<main class="w-[1200px] h-[900px] bg-[#f6f2e9] text-[#201f1b] px-16 py-12 font-sans">
<header class="flex justify-between items-center pb-6 border-b border-current/40"><b class="text-3xl tracking-tight">Zeel Patel</b><span class="text-lg font-mono">THE MET &nbsp; / &nbsp; OPEN DATA &nbsp; / &nbsp; 14 DEC 2026</span></header>
<div class="grid grid-cols-[1fr_1.03fr] gap-12 mt-12">
<div>
<h1 class="text-[115px] font-serif leading-[.95] tracking-[-.035em]">Ten artists.<br><i class="text-[#a44422]">One number.</i></h1>
<div class="font-mono tracking-tight text-[92px] mt-12 leading-none flex items-center">16229<span class="ml-2 border-2 rounded-md border-dashed border-[#a44422] text-[#a44422] p-1">?</span></div>
<p class="mt-12 text-[30px] leading-[1.28] tracking-[-.02em]">The Met’s CSV drops the last digit. In the museum’s API, that digit separates Raphael from Rembrandt.</p>
</div>
<div><div class="flex justify-between font-mono text-lg pb-4 text-[#774e36]"><span>ARTIST</span><span>FULL API ID</span></div>
${people.map((n, i) => `<div class="flex items-center justify-between text-[25px] tracking-tight border-t border-current/20 h-[54px]">${n}<span class="font-mono">16229<b class="text-[#a44422] bg-[#f0d6bf] px-1">${i}</b></span></div>`).join("")}
</div>
</div><footer class="mt-10 border-t border-current/40 pt-5 text-[19px] flex justify-between"><span>Two releases, June 14, 2021. All 273,831 populated cells fit the rule.</span><span>MetObjects.csv &nbsp;·&nbsp; Collection API &nbsp;·&nbsp; CC0</span></footer></main>`;
const css = execFileSync(
  "node_modules/.bin/tailwindcss",
  ["-i", "-", "--minify"],
  {
    input:
      '@import "tailwindcss" source(none); @source "./card.mjs"; @theme { --font-sans: "DM",sans-serif; --font-serif: "Deck",Georgia,serif; --font-mono:"Mono",monospace; }',
    encoding: "utf8",
  },
);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const tab = await browser.newPage({
  viewport: { width: 1200, height: 900 },
  deviceScaleFactor: 1.5,
});
await tab.setContent(
  "<!doctype html><meta charset=utf-8><style>" + font + css + "</style>" + page,
);
await tab.evaluate(() => document.fonts.ready);
await tab.screenshot({ path: root + "/Ten artists.png" });
const footer = await tab.locator("footer").boundingBox();
if (!footer || footer.y + footer.height > 900) throw Error("Poster overflow");
await browser.close();
