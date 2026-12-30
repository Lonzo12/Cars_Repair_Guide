import { chromium } from "playwright";
import assert from "node:assert/strict";
import {
  serviceParts,
  oilScenes,
  airScenes,
  getStepScene,
} from "./service-scenes.js";
import { guides } from "./guides.js";
import { existsSync } from "node:fs";

assert.equal(oilScenes.length, guides.find((g) => g[0] === "oil")[6].length);
assert.equal(airScenes.length, guides.find((g) => g[0] === "filter")[6].length);
for (const spec of [...oilScenes, ...airScenes])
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
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert.equal(
    await page.locator(".scene").getAttribute("data-stage-parts"),
    "engine.oil.filler_cap,engine.oil.filler_gasket",
  );
  await page.locator('[data-part="engine.oil.filler_cap"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filler_cap"]',
  );
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-cap.png" });
  await page.locator('[data-part="engine.oil.filler_gasket"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filler_gasket"]',
  );
  await page.locator("#next").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert.equal(
    await page.locator(".scene").getAttribute("data-stage-parts"),
    "engine.oil.pan,engine.oil.drain_plug,engine.oil.drain_washer",
  );
  await page.waitForSelector('.scene[data-stage-focus="drain_boss"]');
  const drainStart = await page.locator(".scene canvas").screenshot();
  await page.locator("#stage-progress").fill("100");
  await page.waitForSelector('.scene[data-stage-motion="1"]');
  assert(!drainStart.equals(await page.locator(".scene canvas").screenshot()));
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-drain.png" });
  await page.locator('[data-part="engine.oil.pan"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.pan"]',
  );
  assert.equal(
    await page.locator(".scene").getAttribute("data-stage-focus"),
    null,
  );
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-pan.png" });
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
  if (process.env.DOCS === "1")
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
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator("#next").click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_gauge,engine.oil.level_guide"]',
  );
  const dipstickStart = await page.locator(".scene canvas").screenshot();
  await page.locator(".stage-play").click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-motion="1"]',
  );
  assert(
    !dipstickStart.equals(await page.locator(".scene canvas").screenshot()),
  );
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-dipstick.png" });
  await page.locator("#stage-progress").fill("0");
  await page.waitForSelector('.scene[data-stage-motion="0"]');
  await page.locator('[data-part="engine.oil.level_guide"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_guide"]',
  );
  assert(await page.locator(".stage-motion").isHidden());
  await page.locator('[data-part="engine.oil.level_gauge"]').click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_gauge"]',
  );
  await page.locator(".stage-focus").click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-focus="illustrative_level_mark"]',
  );
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-marks.png" });
  await page.locator("#next").click();
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  await page.locator("#next").click();
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Работа завершена",
  );
  // The air-cleaner assets must already be available from the same offline PWA.
  await page.evaluate(() => {
    location.hash = "filter";
  });
  const airParts =
    "engine.air.case,engine.air.cap,engine.air.filter,engine.air.clip";
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  assert.equal(
    await page.locator(".scene").getAttribute("data-stage-instances"),
    "5",
  );
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-air-closed.png" });
  await page.locator("#next").click();
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  const closed = await page.locator(".scene canvas").screenshot();
  await page.locator("#stage-progress").fill("35");
  await page.waitForSelector('.scene[data-stage-motion="0.35"]');
  const unclipped = await page.locator(".scene canvas").screenshot();
  assert(!closed.equals(unclipped));
  await page.locator("#stage-progress").fill("100");
  await page.waitForSelector('.scene[data-stage-motion="1"]');
  assert(!unclipped.equals(await page.locator(".scene canvas").screenshot()));
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-air-open.png" });
  await page.locator("#next").click();
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  const beforeLift = await page.locator(".scene canvas").screenshot();
  await page.locator(".stage-play").click();
  await page.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-motion="1"]',
  );
  assert(!beforeLift.equals(await page.locator(".scene canvas").screenshot()));
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-air-remove.png" });
  for (const key of [
    "engine.air.clip",
    "engine.air.cap",
    "engine.air.case",
    "engine.air.filter",
  ]) {
    await page.locator(`[data-part="${key}"]`).click();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${key}"]`,
    );
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "1",
    );
  }
  if (process.env.DOCS === "1")
    await page
      .locator(".viewer")
      .screenshot({ path: "docs/parts-stage-air-filter.png" });
  await page.locator("#next").click();
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  await page.locator("#stage-progress").fill("40");
  await page.waitForSelector('.scene[data-stage-motion="0.4"]');
  await page.locator("#stage-progress").fill("100");
  await page.waitForSelector('.scene[data-stage-motion="1"]');
  await page.locator("#next").click();
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  await page.reload();
  await page.waitForSelector(
    `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
  );
  for (const width of [320, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await page.locator("#next").click();
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Работа завершена",
  );
  assert.deepEqual(errors, []);
  console.log(
    "Oil and air guide scenes, staged actions, duplicated clips, independent GLBs, offline navigation and four viewports OK",
  );
} finally {
  await browser.close();
}
