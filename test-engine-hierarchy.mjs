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
} from "./vehicle-registry.js";
const a = getAssembly(vid, "engine_core"),
  list = assemblyInstances(a),
  byId = new Map(list.map((i) => [i.id, i])),
  unique = new Set(list.map((i) => i.partId));
assert.equal(validateAssembly(vid, a), 479);
assert.equal(unique.size, 130);
assert.equal(a.sections.length, 4);
assert.equal(Object.keys(a.physicalAliases).length, 13);
assert.equal(a.initialVisible.length, 56);
const raw = new Map(
  a.sections.flatMap((s) =>
    assemblyInstances(getAssembly(vid, s.sourceAssembly)).map((i) => [
      s.id + "/" + i.id,
      i,
    ]),
  ),
);
assert.equal(raw.size, 492);
for (const [alias, id] of Object.entries(a.physicalAliases)) {
  assert(!byId.has(alias));
  assert.equal(raw.get(alias).partId, byId.get(id).partId);
}
assert.deepEqual(byId.get("cylinderhead/casting").position, [0, 0.204, 0]);
assert.deepEqual(
  byId.get("timing_drive/engine.shortblock.crank_timing_pulley").position,
  [0.229, 0, 0],
);
assert.deepEqual(byId.get("oil_pump/housing").position, [0.229, 0, 0]);
assert.equal(
  list.filter((i) => i.partId === "engine.shortblock.secondary_pulley_bolt")
    .length,
  4,
);
assert.equal(
  list.filter((i) => i.partId === "engine.cylinderhead.valve_keeper").length,
  32,
);
const modelPath = new Map(
  getVehicle(vid).parts.map((p) => [p.id, p.asset.replace(/^public\//, "")]),
);
const pathsFor = (ids) =>
  new Set(ids.map((id) => modelPath.get(byId.get(id).partId)));
const initPaths = pathsFor(a.initialVisible);
assert.equal(initPaths.size, 34);
const allPaths = pathsFor(list.map((i) => i.id));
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
  page.setDefaultTimeout(180000);
  const requests = [],
    errors = [];
  page.on("pageerror", (e) => errors.push(e.stack || e.message));
  page.on("request", (req) => {
    const u = new URL(req.url()),
      p = u.pathname.replace(/^\//, "");
    if (allPaths.has(p)) requests.push(p);
  });
  const root = process.env.TEST_URL || "http://127.0.0.1:4173",
    route = root + "/" + assemblyHref(vid, a.id);
  const host = page.locator(".part-model-canvas"),
    canvas = host.locator("canvas");
  const ready = () =>
    page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  const visible = () => host.getAttribute("data-visible-instances");
  const loaded = () => host.getAttribute("data-loaded-instances");
  const state = () => host.getAttribute("data-selection-state");
  const settled = async (n) => {
    await page.waitForFunction((expected) => {
      const e = document.querySelector(".part-model-canvas");
      return (
        e?.dataset.selectionState === "ready" &&
        e.dataset.visibleInstances === String(expected)
      );
    }, n);
  };
  const shot = async (n) => {
    if (process.env.DOCS === "1")
      await page.screenshot({ path: "docs/engine-core-" + n + ".png" });
  };
  await page.goto(root + "/#parts");
  await page.waitForSelector(".assembly-feature");
  assert.equal(requests.length, 0);
  await page.locator(".assembly-feature").filter({ hasText: a.title }).click();
  await ready();
  await settled(56);
  assert.equal(await host.getAttribute("data-assembly-instances"), "479");
  assert.equal(await loaded(), "56");
  assert.deepEqual(new Set(requests), initPaths);
  assert.equal(requests.length, 34);
  await shot("overview-desktop");
  const assembled = await canvas.screenshot();
  await page.locator("#assembly-disassemble").click();
  assert.equal(await host.getAttribute("data-explode-mode"), "sections");
  assert.equal(await host.getAttribute("data-explode"), "1");
  assert(!assembled.equals(await canvas.screenshot()));
  await shot("sections-desktop");
  await page.locator("#assembly-overview").click();
  await settled(56);
  // Offline: unvisited internal camshafts will be unavailable, but the
  // saved overview must remain openable, rather than losing all geometry.
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  const missingOverview = await page.evaluate(
    async (paths) => {
      const saved = new Set();
      for (const key of await caches.keys())
        for (const entry of await (await caches.open(key)).keys())
          saved.add(new URL(entry.url).pathname.slice(1));
      return paths.filter((path) => !saved.has(path));
    },
    [...initPaths],
  );
  assert.deepEqual(
    missingOverview,
    [],
    "first-view models must be saved even before SW control",
  );
  const head = page
    .locator("details.assembly-section")
    .filter({ has: page.locator('[data-isolate-section="cylinderhead"]') });
  await head.locator(".assembly-section-title").click();
  assert.equal(await head.evaluate((e) => e.open), true);
  await page.context().setOffline(true);
  await page.locator('[data-isolate-group="cylinderhead__cams"]').click();
  await page.waitForSelector(
    '.part-model-canvas[data-selection-state="partial"]',
  );
  assert(Number(await visible()) < 32);
  await page.locator("#assembly-overview").click();
  await settled(56);
  await page.context().setOffline(false);
  await page.locator('[data-isolate-group="cylinderhead__cams"]').click();
  await settled(32);
  assert.equal(
    await page
      .locator('[data-isolate-group="cylinderhead__cams"]')
      .getAttribute("aria-pressed"),
    "true",
  );
  await page.locator('[data-explode-mode="parts"]').click();
  await page.locator("#assembly-disassemble").click();
  assert.equal(await host.getAttribute("data-explode-mode"), "parts");
  await shot("camshafts-desktop");
  // A whole system can be loaded without guessing neighbouring parts.
  const before = new Set(requests);
  await page.locator('[data-isolate-section="shortblock"]').click();
  await settled(122);
  const short = page
    .locator("details.assembly-section")
    .filter({ has: page.locator('[data-isolate-section="shortblock"]') });
  assert.equal(await short.evaluate((e) => e.open), true);
  assert.equal(
    await page
      .locator('[data-isolate-section="shortblock"]')
      .getAttribute("aria-pressed"),
    "true",
  );
  const allowed = new Set([
    ...before,
    ...pathsFor(
      list.filter((i) => i.sourceAssembly === "shortblock").map((i) => i.id),
    ),
  ]);
  assert(
    [...new Set(requests)].every((p) => allowed.has(p)),
    "unselected systems must not download",
  );
  await shot("cranktrain-desktop");
  // Full detail is explicitly opt-in and all physical identities are present.
  await page.locator("#assembly-show-all").click();
  await settled(479);
  assert.equal(await loaded(), "479");
  assert.equal(new Set(requests).size, 130);
  await page.locator("#assembly-assemble").click();
  await shot("all-assembled-desktop");
  await page.locator('[data-explode-mode="sections"]').click();
  await page.locator("#assembly-disassemble").click();
  await shot("all-sections-desktop");
  await page.locator('[data-explode-mode="parts"]').click();
  await shot("all-parts-desktop");
  const uniqueRequests = requests.length;
  await page.locator("#assembly-overview").click();
  await settled(56);
  await page.locator("#assembly-show-all").click();
  await settled(479);
  assert.equal(
    requests.length,
    uniqueRequests,
    "reselecting loaded parts must reuse roots",
  );
  await page.locator("#assembly-overview").click();
  await settled(56);
  // Mobile responsive hierarchy, direct part and source assembly links.
  for (const width of [320, 390]) {
    await page.setViewportSize({ width, height: 844 });
    await page.evaluate(() => scrollTo(0, 0));
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await shot("overview-mobile");
  await page.locator('[data-isolate-section="oil_pump"]').click();
  await settled(33);
  const oil = page
    .locator("details.assembly-section")
    .filter({ has: page.locator('[data-isolate-section="oil_pump"]') });
  assert.equal(
    await oil.locator(".assembly-section-link").getAttribute("href"),
    assemblyHref(vid, "oil_pump"),
  );
  await page.locator('[data-isolate-group="oil_pump__rotors"]').click();
  await settled(8);
  await page.locator('[data-explode-mode="parts"]').click();
  await page.locator("#assembly-disassemble").click();
  await shot("oil-group-mobile");
  await page.locator('[data-isolate="oil_pump/rotor-outer"]').click();
  await settled(1);
  await page.goto(root + "/" + partHref(vid, "engine.oilpump.rotor_outer"));
  await ready();
  assert((await canvas.screenshot()).length > 2000);
  // Fully cached overview remains accessible without network.
  await page.context().setOffline(true);
  await page.goto(route);
  await ready();
  await settled(56);
  await page.locator('[data-isolate-section="timing_drive"]').click();
  await settled(53);
  await page.context().setOffline(false);
  await page.goto(root + "/#engine");
  await page.waitForSelector(".motor-assembly-link");
  assert.equal(
    await page.locator(".motor-assembly-link").getAttribute("href"),
    assemblyHref(vid, "engine_core"),
  );
  await page.locator(".motor-assembly-link").click();
  await ready();
  await settled(56);
  assert.deepEqual(errors, []);
  console.log(
    "Engine hierarchy: 479 physical instances, 130 unique, 13 aliases, initial 34 GLBs/56 visible, progressive sections, all details, mode, mobile, uncached offline recovery and cached offline OK",
  );
} finally {
  await browser.close();
}
