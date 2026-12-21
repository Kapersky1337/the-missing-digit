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
    "lead.ts",
  ],
  { stdio: "inherit" },
);
const js = buildSync({
  entryPoints: ["lead.ts"],
  bundle: true,
  write: false,
  minify: true,
}).outputFiles[0].text;
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {chromium} from 'playwright'
const artists=['Pierre Ranson','Raphael','Armand-Albert Rateau','Robert Rauschenberg','Charles Ray','Odilon Redon','Ad Reinhardt','Rembrandt','Seymour Remenick','Frederic Remington']
const ids=[189410,437373,487409,346968,267271,339671,481518,438379,459586,11861]
const names=artists.map((n,i)=>'<a class="flex justify-between items-center gap-2 py-3 border-b border-black/20 hover:text-[#943817]" href="https://collectionapi.metmuseum.org/public/collection/v1/objects/'+ids[i]+'"><span>'+n+'</span><span class="font-mono">16229<b class="bg-[#eed8c4] text-[#943817] px-1">'+i+'</b> ↗</span></a>').join('')
const styles=execFileSync('node_modules/.bin/tailwindcss',['-i','-','--minify'],{input:'@import "tailwindcss" source(none); @source "./lead.html"; @source "./lead.mjs"; @source "./lead.ts"; @theme { --font-sans: "DM",sans-serif;--font-serif:"Deck",Georgia,serif; --font-mono:"Mono",monospace; }',encoding:"utf8"})
writeFileSync(root+'/index.html',readFileSync('lead.html','utf8').replace('@@STYLES@@',()=>font+styles).replace('@@JS@@',()=>js).replace('@@NAMES@@',()=>names).replace('@@RECORDS@@',()=>execFileSync('python3',['records.py'],{encoding:'utf8'})))
const browser=await chromium.launch({channel:'chrome',headless:true})
try {
 for(const width of [1360,390,320]){
  const p=await browser.newPage({viewport:{width,height:920}})
  const errors=[];p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(root+'/index.html').href)
  await p.evaluate(()=>document.fonts.ready)
  await p.screenshot({path: 'proof'+width+'.png'})
  await p.click('#restore')
  assert.equal(await p.locator('[data-digit]').allTextContents().then(a=>a.join('')),'17')
  assert.equal(await p.locator('#names a').count(),10)
  assert(await p.evaluate(()=>innerWidth>=document.documentElement.scrollWidth && [...document.images].every(im=>im.naturalWidth>0)))
  assert.equal(await p.locator('#marks i').count(),417)
  for (const [i,n] of [8,329,80].entries()) assert.equal(await p.locator('#marks i[data-kind="'+i+'"]').count(),n)
  assert.equal(await p.innerText('#credit'),'Frederic Remington')
  await p.locator('#marks i[data-kind="1"]').first().click()
  assert.match(await p.innerText('#credit'),/Rembrandt/)
  await p.locator('#row').press('End')
  assert.equal(await p.innerText('#number'),'417 / 417')
  await p.locator('#row').press('Home')
  assert.match(await p.getAttribute('#object','href'),/11861$/)
  await p.locator('#file').screenshot({path:'file'+width+'.png'})
  await p.addScriptTag({path:'node_modules/axe-core/axe.min.js'})
  const v=await p.evaluate(async()=>(await axe.run({runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa']})).violations.map(v=>[v.id,v.nodes[0].target]))
  console.log(width,v,errors)
  assert.deepEqual(v,[]); assert.deepEqual(errors,[])
  await p.close()
 }
 const cover=await browser.newPage({viewport:{width:1200,height:630}})
 await cover.goto(pathToFileURL(root+'/index.html').href)
 await cover.evaluate(()=>{
   document.querySelector('header').remove()
   document.querySelector('#restore').parentElement.remove()
   const credit=document.querySelector('main section p')
   credit.textContent='Zeel Patel   /   The Met   /   Open data'
   document.querySelector('#caption').textContent='14 Dec 2026   ·   MetObjects.csv   ·   The Met, CC0'
 })
 await cover.evaluate(()=>document.fonts.ready)
 await cover.screenshot({path:root+'/cover.jpg',quality:94})
}finally{await browser.close()}
