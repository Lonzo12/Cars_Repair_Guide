import { chromium } from "playwright";
import assert from "node:assert/strict";
import { serviceParts, oilScenes, getStepScene } from "./service-scenes.js";
import { guides } from "./guides.js";
import { existsSync } from "node:fs";

assert.equal(oilScenes.length, guides.find((g) => g[0] === "oil")[6].length);
for (const spec of oilScenes)
  for (const id of spec.ids || []) {
    assert(serviceParts[id]);
    assert(existsSync("public/parts/raum-5efe/" + serviceParts[id].file));
  }
assert.equal(getStepScene("battery", 0), null);
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
  });
  page.setDefaultTimeout(20000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") console.log("console", m.text());
  });
  await page.goto("http://127.0.0.1:4173/#oil");
  await page.waitForSelector(".modes button:last-child");
  assert.equal(
    await page.locator("#step h2").textContent(),
    guides.find((g) => g[0] === "oil")[6][0][0],
  );
  await page.locator("#next").click();
  await page.waitForSelector(".viewer.engine");
  await page.locator("#next").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert.equal(
    await page.locator(".scene").getAttribute("data-stage-parts"),
    "engine.oil.drain_plug,engine.oil.drain_washer",
  );
  await page
    .locator(".viewer")
    .screenshot({ path: "docs/parts-stage-drain.png" });
  await page.locator('[data-part="engine.oil.drain_washer"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.drain_washer"]',
  );
  const one = await page.locator(".scene canvas").screenshot();
  await page.locator('[data-part="engine.oil.drain_plug"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.drain_plug"]',
  );
  assert(!one.equals(await page.locator(".scene canvas").screenshot()));
  await page.locator("#next").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert(
    (await page.locator(".scene").getAttribute("data-stage-parts")).includes(
      "engine.oil.filter",
    ),
  );
  await page.locator('[data-part="engine.oil.filter"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filter"]',
  );
  await page
    .locator(".viewer")
    .screenshot({ path: "docs/parts-stage-filter.png" });
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
  });
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.context().setOffline(true);
  await page.reload();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert(
    (await page.locator(".scene").getAttribute("data-stage-parts")).includes(
      "engine.oil.filter",
    ),
  );
  await page.locator(".modes button:last-child").click();
  assert.equal(await page.locator(".modes .active").textContent(), "Деталь");
  await page.locator("#step-visual .stage-open").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  for (const width of [320, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await page.locator("#next").click();
  await page.waitForSelector(".viewer.engine");
  await page.locator("#next").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  await page.locator("#next").click();
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Работа завершена",
  );
  assert.deepEqual(errors, []);
  console.log(
    "Oil guide stages, individual GLB selection, offline restore, existing Detail mode and four viewport widths OK",
  );
} finally {
  await browser.close();
}
