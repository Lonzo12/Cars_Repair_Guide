import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  getAssembly,
  getVehicle,
  DEFAULT_VEHICLE_ID as vid,
  assemblyInstances,
  assemblyHref,
  partHref,
} from "./vehicle-registry.js";
const a = getAssembly(vid, "engine_core"),
  list = assemblyInstances(a),
  paths = new Map(
    getVehicle(vid).parts.map((p) => [p.id, p.asset.replace("public/", "")]),
  );
const wanted = [
  ...new Set(
    list
      .filter((i) => a.initialVisible.includes(i.id))
      .map((i) => paths.get(i.partId)),
  ),
];
const b = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  p.setDefaultTimeout(90000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173",
    route = root + "/" + assemblyHref(vid, "engine_core");
  p.on("pageerror", (e) => console.log("error", e.message));
  await p.goto(root + "/#parts");
  await p.waitForSelector(".assembly-feature");
  await p.locator(".assembly-feature").filter({ hasText: a.title }).click();
  await p.waitForSelector('.part-model-canvas[data-selection-state="ready"]');
  await p.evaluate(() => navigator.serviceWorker.ready);
  await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
  const stats = await p.evaluate(async (wanted) => {
    let entries = [];
    for (const key of await caches.keys()) {
      const c = await caches.open(key);
      entries.push(
        ...(await c.keys()).map((r) => new URL(r.url).pathname.slice(1)),
      );
    }
    return {
      wanted: wanted.length,
      missing: wanted.filter((x) => !entries.includes(x)),
      caches: await caches.keys(),
    };
  }, wanted);
  assert.deepEqual(stats.missing, [], "first-view model cache completeness");
  console.log("Fresh overview saved:", stats.wanted, "unique GLBs");
  await p.goto(root + "/" + partHref(vid, "engine.oilpump.rotor_outer"));
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await p.context().setOffline(true);
  await p.goto(route);
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await p.waitForFunction(
    () =>
      document.querySelector(".part-model-canvas")?.dataset.selectionState !==
      "loading",
  );
  const state = await p
    .locator(".part-model-canvas")
    .evaluate((e) => ({ ...e.dataset }));
  assert.equal(state.selectionState, "ready");
  assert.equal(state.visibleInstances, "56");
  await p.context().setOffline(false);
  await p.goto(root + "/#engine");
  await p.waitForSelector(".motor-assembly-link");
  assert.equal(
    await p.locator(".motor-assembly-link").getAttribute("href"),
    assemblyHref(vid, "engine_core"),
  );
  await p.locator(".motor-assembly-link").click();
  await p.waitForSelector(".part-model-canvas[data-selection-state=ready]");
  console.log("Offline overview and original engine route OK");
} finally {
  await b.close();
}
