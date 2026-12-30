import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  getAssembly,
  getVehicle,
  assemblyInstances,
  assemblyHref,
  partHref,
  validateAssembly,
  DEFAULT_VEHICLE_ID as vid,
  filterParts,
} from "./vehicle-registry.js";
// Verify actual manifest identities independently from browser rendering.
const assembly = getAssembly(vid, "alternator_70"),
  instances = assemblyInstances(assembly);
const unique = new Set(instances.map((i) => i.partId));
assert.equal(validateAssembly(vid, assembly), 52);
assert.equal(unique.size, 33);
assert.equal(filterParts(getVehicle(vid), { group: "charging" }).length, 33);
assert.equal(
  instances.filter((i) => i.partId === "engine.charging.through_bolt").length,
  4,
);
assert.equal(
  instances.filter((i) => i.partId === "engine.charging.brush_spring").length,
  2,
);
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
    viewport: { width: 1360, height: 1000 },
  });
  page.setDefaultTimeout(90000);
  const errors = [],
    assetRequests = [];
  page.on("pageerror", (e) => errors.push(e.stack || e.message));
  page.on("request", (req) => {
    if (
      req.url().includes("/parts/raum-5efe/alternator-") &&
      req.url().includes(".glb")
    )
      assetRequests.push(req.url());
  });
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  const route = root + "/" + assemblyHref(vid, assembly.id);
  const ready = () =>
    page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  const canvas = page.locator(".part-model-canvas canvas");
  const shot = async (name) => {
    if (process.env.DOCS === "1")
      await page.screenshot({ path: "docs/alternator-" + name + ".png" });
  };
  await page.goto(root + "/#parts");
  await page.waitForSelector(".assembly-feature");
  assert.equal(
    assetRequests.length,
    0,
    "catalogue should not download assemblies automatically",
  );
  await page
    .locator(".assembly-feature")
    .filter({ hasText: "Генератор 5E-FE" })
    .click();
  await ready();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-assembly-instances"),
    "52",
  );
  assert.equal(new Set(assetRequests).size, 33);
  assert.equal(
    assetRequests.length,
    33,
    "repeated instances should reuse GLB decodes",
  );
  assert(assetRequests.every((url) => /\?v=[a-f0-9]{64}$/.test(url)));
  await shot("assembled-desktop");
  const assembled = await canvas.screenshot();
  await page.locator("#assembly-disassemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="1"]');
  assert(
    !assembled.equals(await canvas.screenshot()),
    "explode must visibly change geometry",
  );
  await shot("exploded-desktop");
  await page.locator('[data-isolate="rotor"]').click();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-visible-instances"),
    "1",
  );
  await shot("isolated-desktop");
  await page.locator("#assembly-show-all").click();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-visible-instances"),
    "52",
  );
  const housingCount = assembly.groups.find((g) => g.id === "frames").instances
    .length;
  await page.locator('[data-group-check="frames"]').uncheck();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-visible-instances"),
    String(52 - housingCount),
  );
  await page.locator('[data-group-check="frames"]').check();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-visible-instances"),
    "52",
  );
  await page.locator("#assembly-assemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="0"]');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => scrollTo(0, 0));
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await shot("assembled-mobile");
  await page.locator("#assembly-disassemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="1"]');
  await shot("exploded-mobile");
  // Direct independent component and link back to the assembly.
  await page.goto(root + "/" + partHref(vid, "engine.charging.rotor"));
  await ready();
  const partView = await canvas.screenshot();
  assert(partView.length > 2000);
  await shot("rotor-mobile");
  await page.locator(".part-related", { hasText: "Генератор 5E-FE" }).click();
  await ready();
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.context().setOffline(true);
  await page.goto(route);
  await ready();
  assert.equal(
    await page
      .locator(".part-model-canvas")
      .getAttribute("data-assembly-instances"),
    "52",
  );
  await page.locator("#assembly-disassemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="1"]');
  await page.context().setOffline(false);
  assert.deepEqual(errors, []);
  console.log(
    "Alternator assembly: 33 unique GLBs, 52 instances, explode/reassemble, group visibility, isolate, independent part, mobile and offline OK",
  );
} finally {
  await browser.close();
}
