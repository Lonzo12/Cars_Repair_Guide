import assert from "node:assert/strict";
import { chromium } from "playwright";
import { guides } from "./guides.js";
import { ignitionScenes } from "./service-scenes.js";
const guide = guides.find((g) => g[0] === "ignition");
assert.equal(guide[6].length, ignitionScenes.length);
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
  const errors = [];
  page.on("pageerror", (e) => {
    errors.push(e.stack || e.message);
    console.error(e.stack || e.message);
  });
  page.setDefaultTimeout(60000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  await page.goto(root + "/#ignition");
  const ready = async (spec) =>
    page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="' +
        spec.ids.join(",") +
        '"]',
    );
  for (let i = 0; i < ignitionScenes.length; i++) {
    const spec = ignitionScenes[i];
    await ready(spec);
    assert.equal(await page.locator("#step h2").textContent(), guide[6][i][0]);
    if ([1, 5].includes(i)) {
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-focus"),
        "plug_boot_open_bore",
      );
    }
    if (i === 0) {
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "27",
      );
      await page.locator(".modes button:last-child").click();
      await ready(spec);
    }
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/ignition-stage-" + (i + 1) + "-start.png" });
    if (spec.motion) {
      const b = await page.locator(".scene canvas").screenshot();
      await page.locator("#stage-progress").fill("100");
      await page.waitForSelector('.scene[data-stage-motion="1"]');
      assert(!b.equals(await page.locator(".scene canvas").screenshot()));
      if (process.env.DOCS === "1")
        await page
          .locator(".viewer")
          .screenshot({ path: "docs/ignition-stage-" + (i + 1) + "-end.png" });
    }
    if (i === 2) {
      await page
        .locator(".stage-parts button")
        .filter({ hasText: "Свеча зажигания" })
        .click();
      await page.waitForSelector(
        '.scene[data-stage-state="ready"][data-stage-parts="engine.ignition.spark_plug"]',
      );
      await page.locator(".stage-parts button").first().click();
      await ready(spec);
    }
    await page.locator("#next").click();
  }
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Работа завершена",
  );
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.context().setOffline(true);
  await page.reload();
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Работа завершена",
  );
  await page.locator(".modes button:last-child").click();
  await page.context().setOffline(false);
  assert.deepEqual(errors, []);
  console.log(
    "Six ignition guide stages, four plug instances, animations, isolation and offline progress OK",
  );
} finally {
  await browser.close();
}
