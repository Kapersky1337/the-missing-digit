import { chromium } from "playwright"
import { pathToFileURL } from "node:url"
import assert from "node:assert/strict"
const browser=await chromium.launch({channel:'chrome',headless:true})
const url=process.argv[2]||pathToFileURL('../index.html').href
try{
 const page=await browser.newPage()
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const check=async()=>assert(await page.evaluate(()=> document.documentElement.scrollWidth<=innerWidth))
 for(const width of [1160,390,320,768]){
  await page.setViewportSize({width,height:920});await page.goto(url)
  await page.evaluate(()=>document.fonts.ready)
  await page.waitForSelector('#hits article',{timeout:5000})
  await check()
  await page.locator('#change').click()
  assert.equal(await page.locator("#name").textContent(),"Myer Myers")
  await page.waitForFunction(()=>document.querySelector('#thumb').naturalWidth===599,undefined,{timeout:3500})
  await page.evaluate(()=>window.scrollTo(0,0))

  await check()
  await page.locator('#change').click()
  assert.equal(await page.locator("#name").textContent(),"Han Gan")
  await page.fill("#search","39901")
  assert((await page.locator("#hits").innerText()).includes("Han Gan"))
  await page.fill("#search","zzzz34567899")
  assert.equal(await page.locator("#hits article").count(),0)
  await page.locator('[data-id=""]').click()
  await page.click("#more")
  assert.equal(await page.locator("#hits article").count(),16)
  await page.click("#draw")
  assert.equal(await page.locator("#hits article").count(),1)
  await page.goto(url+'#id-11573')
  await page.waitForFunction(()=>document.querySelector('#hits').textContent.includes('Myer Myers'),undefined,{timeout:2500})
  await check()
  await page.addScriptTag({path:'node_modules/axe-core/axe.min.js'})
  console.log(width,await page.evaluate(async()=> (await axe.run()).violations.map(x=>[x.id,x.nodes[0].target])))
  await page.goto('about:blank')
 }
 assert.deepEqual(errors,[])
}finally{await browser.close()}
