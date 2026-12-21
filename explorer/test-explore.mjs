import { chromium } from "playwright";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  for (const width of [1360, 390, 320]) {
    const page = await browser.newPage({
      viewport: { width, height: 970 },
      reducedMotion: "reduce",
    });
    const errors = [];
    page.on("pageerror", (err) => errors.push(err.message));
    await page.goto(
      pathToFileURL((process.argv[2] ?? "..") + "/keys/Explore.html").href,
    );
    await page.waitForSelector("article", { timeout: 7000 });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: "explore" + width + ".png" });
    const title = () => page.locator("article").first().innerText();
    assert.match(await page.innerText("#status"), /of 417 records/);
    assert.match(await page.innerText("#both"), /418$/);
    await page.click("#object");
    assert.equal(await page.locator("article").count(), 1);
    assert.match(await title(), /Bierstadt/);
    await page.click("#both");
    assert.match(await page.innerText("#status"), /of 418 records/);
    await page.click("#csv");
    const log = async () =>
      console.log(
        await page.innerText("#status"),
        (await title()).slice(0, 130),
      );
    console.log(
      width,
      await page
        .locator("article code")
        .allTextContents()
        .then((a) => a.slice(0, 10)),
    );
    assert.deepEqual(
      (await page.locator("article code").allTextContents()).slice(0, 10),
      Array.from({ length: 10 }, (_, i) => "16229" + i),
    );
    await page.locator("#digits button").nth(3).click();
    assert.equal(await page.innerText("#artist"), "Robert Rauschenberg");
    assert((await page.getAttribute("#proof", "href")).endsWith("/346968"));
    await page.locator("#digits button").nth(1).click();
    assert.equal(await page.innerText("#artist"), "Raphael");
    await page.click("#more");
    assert.equal(await page.locator("article").count(), 60);
    for (const btn of await page.locator("#samples button").all()) {
      await btn.click();
      if (width === 1360) await log();
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.click('[data-query="12023"]');
    assert((await title()).includes("12023"));
    await page.click('[data-query="447051"]');
    assert((await title()).includes("165522"));
    await page.fill("#q", "");
    await page.selectOption("#filter", "0");
    await page.waitForFunction(
      () => document.querySelector("#status").textContent.includes("14,387"),
      null,
      { timeout: 3000 },
    );
    await page.selectOption("#filter", "all");
    assert.equal(await page.locator("#scope").isVisible(), false);
    assert((await page.innerText("#status")).includes("304,000"));
    await page.fill("#q", "zqxjqxyz");
    await page.waitForFunction(
      () => document.querySelector("#status").textContent.includes("No match"),
      null,
      { timeout: 3000 },
    );
    await page.click('[data-query="16229"]');
    await page.addScriptTag({ path: "node_modules/axe-core/axe.min.js" });
    const issues = await page.evaluate(async () =>
      (
        await axe.run(document, {
          runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"],
        })
      ).violations.map((v) => [v.id, v.nodes.slice(0, 2).map((n) => n.target)]),
    );
    console.log("a11y", issues);
    assert.deepEqual(issues, []);
    await page.goto(page.url().split("?")[0] + "?object=16229");
    await page.waitForSelector("article");
    assert.match(await title(), /Bierstadt/);
    await page.goto(page.url().split("?")[0] + "?csv=16229");
    await page.waitForSelector("article");
    assert.match(await page.innerText("#status"), /of 417 records/);
    assert.deepEqual(errors, []);
    await page.close();
  }
} finally {
  await browser.close();
}
