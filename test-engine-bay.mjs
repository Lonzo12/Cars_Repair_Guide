import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  getAssembly,
  validateAssembly,
  assemblyInstances,
  assemblyHref,
  partHref,
} from "./vehicle-registry.js";
const a = getAssembly(vid, "engine_bay"),
  all = assemblyInstances(a),
  unique = new Set(all.map((i) => i.partId));
assert.equal(validateAssembly(vid, a), 1387);
assert.equal(unique.size, 549);
assert.equal(a.initialVisible.length, 620);
assert.equal(a.sections.length, 26);
const raw = a.sections.reduce(
  (n, s) => n + assemblyInstances(getAssembly(vid, s.sourceAssembly)).length,
  0,
);
assert.equal(raw-18, all.length);
assert.equal(Object.keys(a.physicalAliases).length,18);
assert.equal(
  a.initialVisible.filter((x) => x.startsWith("cooling_hose_set/")).length,
  0,
);
const b = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  const p = await b.newPage({ viewport: { width: 1360, height: 1000 } });
  p.setDefaultTimeout(180000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173",
    route = root + "/" + assemblyHref(vid, a.id),
    host = p.locator(".part-model-canvas");
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (m) => {
    if (m.type() === "error") console.log("console", m.text().slice(0, 400));
  });
  async function settle(n) {
    await p.waitForFunction((n) => {
      const e = document.querySelector(".part-model-canvas");
      return (
        e?.dataset.selectionState === "ready" &&
        Number(e.dataset.visibleInstances) === n
      );
    }, n);
    await p.evaluate(
      () =>
        new Promise((r) =>
          requestAnimationFrame(() => requestAnimationFrame(r)),
        ),
    );
    return await host.evaluate((e) => ({
      visible: +e.dataset.visibleInstances,
      batched: +e.dataset.batchedVisible,
      avoided: +e.dataset.avoidedMeshDraws,
      calls: +e.dataset.renderCalls,
    }));
  }
  const shot = async (name) => {
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/engine-bay-" + name + ".png" });
  };
  try {
    await p.goto(route);
    console.log("bay initial", await settle(620));
    await shot("overview-desktop");
    await p.locator("#assembly-disassemble").click();
    await shot("sections-exploded");
    await p.locator("#assembly-overview").click();
    await settle(620);
    await p.locator('[data-isolate-section="water_pump"]').click();
    await settle(49);
    await p.locator('[data-explode-mode="parts"]').click();
    await p.locator("#assembly-disassemble").click();
    await shot("water-pump-exploded");
    await p.locator('[data-isolate-section="cooling_hose_set"]').click();
    await settle(15);
    await p.locator("#assembly-assemble").click();
    await shot("hoses-layout");
    await p.locator("#assembly-overview").click();
    await settle(620);
    await p.setViewportSize({ width: 390, height: 844 });
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await shot("overview-mobile");
    await p.locator('[data-isolate-section="alternator_70"]').click();
    await settle(52);
    await shot("alternator-mobile");
    await p.setViewportSize({ width: 1360, height: 1000 });
    for (const [section, count] of [["intake_manifold",19],["exhaust_manifold",22],["throttle_body",29],["fuel_delivery",20],["accessory_drive",12],["ac_compressor",79],["power_steering_pump_core",53],["secondary_accessory_drive",4]]) {
      await p.locator('[data-isolate-section="' + section + '"]').click();
      await settle(count);
      await p.locator("#assembly-assemble").click();
      await shot(section);
      console.log("bay section", section, count);
    }
    await p.locator("#assembly-show-all").click();
    console.log("bay all", await settle(1387));
    await p.locator("#assembly-overview").click();
    await settle(620);
    await p.evaluate(() => navigator.serviceWorker.ready);
    await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
    await p.context().setOffline(true);
    await p.goto(route);
    await settle(620);
    await p.context().setOffline(false);
    await p.goto(root + "/#engine");
    await p.waitForSelector(".motor-bay-link");
    assert.equal(
      await p.locator(".motor-bay-link").getAttribute("href"),
      assemblyHref(vid, a.id),
    );
    await p.locator(".motor-bay-link").click();
    await settle(620);
    assert.deepEqual(errors, []);
    console.log(
      "1387 physical instances, overview, sections, parts, mobile, full selection, offline and old link verified",
    );
  } catch (e) {
    console.log(
      "STATE",
      await p.evaluate(() => ({
        hash: location.hash,
        state: document.querySelector(".part-model-canvas")?.dataset,
        reason: document.querySelector(".part-view-status")?.textContent,
      })),
    );
    throw e;
  }
} finally {
  await b.close();
}
