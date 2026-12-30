import assert from "node:assert/strict";
import { chromium } from "playwright";
import { corePartPaths } from "./model-assets.js";
import {
  getVehicle,
  DEFAULT_VEHICLE_ID as vid,
  partHref,
  partAssetPath,
} from "./vehicle-registry.js";
const vehicle = getVehicle(vid);
const parts = vehicle.parts.filter((p) => p.id.startsWith("engine.ignition."));
assert(parts.length >= 12);
assert.equal(new Set(parts.map((p) => p.oemReference)).size, parts.length);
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
    viewport: { width: 1280, height: 900 },
  });
  const errors = [];
  const requests = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("request", (r) => {
    if (r.url().includes("ignition-") && r.url().includes(".glb"))
      requests.push(r.url());
  });
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  await page.goto(root + "/#parts");
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.locator('button[data-group="ignition"]').click();
  assert.equal(await page.locator(".part-card").count(), parts.length);
  assert.equal(requests.length, 0);
  await page.locator("#parts-search").fill("9091901192");
  assert.equal(await page.locator(".part-card").count(), 1);
  await page.locator(".part-card").click();
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert(
    requests.some((u) =>
      corePartPaths.has(partAssetPath(vid, parts[0].id))
        ? u.endsWith("ignition-spark-plug.glb")
        : /ignition-spark-plug.glb\?v=[a-f0-9]{64}$/.test(u),
    ),
  );
  assert(
    (await page.locator(".part-detail-info").textContent()).includes(
      "Номинальный электродный зазор",
    ),
  );
  if (process.env.DOCS === "1")
    await page.screenshot({ path: "docs/ignition-plug-desktop.png" });
  const canvas = page.locator(".part-model-canvas canvas");
  const rect = await canvas.boundingBox(),
    before = await canvas.screenshot();
  await page.mouse.move(rect.x + rect.width * 0.5, rect.y + rect.height * 0.5);
  await page.mouse.down();
  await page.mouse.move(
    rect.x + rect.width * 0.64,
    rect.y + rect.height * 0.65,
    { steps: 6 },
  );
  await page.mouse.up();
  assert(!before.equals(await canvas.screenshot()));
  for (const p of parts.slice(1)) {
    await page.goto(root + "/" + partHref(vid, p.id));
    await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    assert.equal(
      await page.locator(".part-detail-heading h1").textContent(),
      p.nameRu,
    );
    if (process.env.DOCS === "1" && p.id.endsWith("coil_14"))
      await page.screenshot({ path: "docs/ignition-coil-desktop.png" });
    if (process.env.DOCS === "1" && p.id.endsWith("lead_1"))
      await page.screenshot({ path: "docs/ignition-lead-desktop.png" });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.context().setOffline(true);
  await page.goto(root + "/" + partHref(vid, parts[0].id));
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  if (process.env.DOCS === "1")
    await page.screenshot({ path: "docs/ignition-plug-mobile.png" });
  assert.deepEqual(errors, []);
  console.log(
    `All ${parts.length} ignition GLBs independently loaded, OEM search, rotation, versioned optional request and offline mobile plug OK`,
  );
} finally {
  await browser.close();
}
