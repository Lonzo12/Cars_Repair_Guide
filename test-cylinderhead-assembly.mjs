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
const a = getAssembly(vid, "cylinderhead"),
  instances = assemblyInstances(a);
const count = instances.length,
  unique = new Set(instances.map((i) => i.partId));
assert.equal(validateAssembly(vid, a), 271);
assert.equal(unique.size, 43);
assert.equal(
  filterParts(getVehicle(vid), { group: "cylinderhead" }).length,
  35,
);
for (const [id, n] of [
  ["valve_intake", 8],
  ["valve_exhaust", 8],
  ["valve_spring", 16],
  ["valve_keeper", 32],
  ["cam_cap_bolt", 20],
]) {
  assert.equal(
    instances.filter((i) => i.partId === "engine.cylinderhead." + id).length,
    n,
  );
}
assert.equal(
  instances.filter((i) => i.partId === "engine.ignition.spark_plug").length,
  4,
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
  page.setDefaultTimeout(120000);
  const errors = [],
    requests = [];
  page.on("pageerror", (e) => errors.push(e.stack || e.message));
  page.on("request", (req) => {
    if (
      req.url().includes("/parts/raum-5efe/cylinderhead-") &&
      req.url().includes(".glb")
    )
      requests.push(req.url());
  });
  const root = process.env.TEST_URL || "http://127.0.0.1:4173",
    route = root + "/" + assemblyHref(vid, a.id);
  const ready = () =>
    page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  const host = page.locator(".part-model-canvas"),
    canvas = host.locator("canvas");
  const visible = () => host.getAttribute("data-visible-instances");
  const shot = async (name) => {
    if (process.env.DOCS === "1")
      await page.screenshot({ path: "docs/cylinderhead-" + name + ".png" });
  };
  await page.goto(root + "/#parts");
  await page.waitForSelector(".assembly-feature");
  assert.equal(requests.length, 0);
  await page.locator(".assembly-feature").filter({ hasText: a.title }).click();
  await ready();
  assert.equal(
    await host.getAttribute("data-assembly-instances"),
    String(count),
  );
  assert.equal(await visible(), String(count));
  assert.equal(new Set(requests).size, 35);
  assert.equal(requests.length, 35);
  assert(requests.every((url) => /\?v=[a-f0-9]{64}$/.test(url)));
  // On desktop be able to inspect the covered cylinder head, exploded whole
  // assembly, and each valve-bank group directly from its collapsed header.
  await shot("assembled-desktop");
  const assembled = await canvas.screenshot();
  await page.locator("#assembly-disassemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="1"]');
  assert(!assembled.equals(await canvas.screenshot()));
  await shot("exploded-desktop");
  const valveGroup = page.locator('[data-isolate-group="intake_1"]');
  const details = page
    .locator("details.assembly-group")
    .filter({ has: valveGroup });
  assert.equal(await details.getAttribute("open"), null);
  await valveGroup.click();
  assert.equal(await visible(), "22");
  assert.equal(await valveGroup.getAttribute("aria-pressed"), "true");
  assert.equal(await details.evaluate((e) => e.open), true);
  await shot("valves-desktop");
  await page.locator('[data-isolate="intake_1_1_valve-intake"]').click();
  assert.equal(await visible(), "1");
  await shot("valve-isolated-desktop");
  await page.locator("#assembly-show-all").click();
  assert.equal(await visible(), String(count));
  assert.equal(await valveGroup.getAttribute("aria-pressed"), "false");
  await page.locator('[data-group-check="cover"]').uncheck();
  assert.equal(
    await visible(),
    String(count - a.groups.find((g) => g.id === "cover").instances.length),
  );
  await page.locator("#assembly-assemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="0"]');
  await shot("open-head-desktop");
  // Independent casting and actual chambers on an isolated model.
  await page.locator('[data-isolate-group="casting"]').click();
  await page.locator('[data-isolate="casting"]').click();
  assert.equal(await visible(), "1");
  await shot("casting-desktop");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => scrollTo(0, 0));
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await shot("casting-mobile");
  await page.locator('[data-isolate-group="exhaust_2"]').click();
  assert.equal(await visible(), "22");
  await page.locator("#assembly-disassemble").click();
  await page.waitForSelector('.part-model-canvas[data-explode="1"]');
  await shot("valves-mobile");
  await page.goto(
    root + "/" + partHref(vid, "engine.cylinderhead.valve_exhaust"),
  );
  await ready();
  assert((await canvas.screenshot()).length > 2000);
  await shot("individual-mobile");
  await page.locator(".part-related", { hasText: a.title }).click();
  await ready();
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.context().setOffline(true);
  await page.goto(route);
  await ready();
  assert.equal(
    await host.getAttribute("data-assembly-instances"),
    String(count),
  );
  await page.locator('[data-isolate-group="cams"]').click();
  assert.equal(await visible(), "32");
  await page.context().setOffline(false);
  assert.deepEqual(errors, []);
  console.log(
    "Cylinder head: 35 new models, 43 unique, 271 instances, 16 valves/32 keepers, group isolate, individual, mobile and offline OK",
  );
} finally {
  await browser.close();
}
