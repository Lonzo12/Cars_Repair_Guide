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
const a = getAssembly(vid, "radiator_module"),
  list = assemblyInstances(a);
assert.equal(validateAssembly(vid, a), 281);
assert.equal(new Set(list.map((i) => i.partId)).size, 36);
assert.equal(a.initialVisible.length, 257);
assert.equal(list.filter((i) => i.id.startsWith("tube_")).length, 70);
assert.equal(list.filter((i) => i.id.startsWith("fin_strip_")).length, 69);
assert.equal(validateAssembly(vid, getAssembly(vid, "coolant_reservoir")), 7);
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
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  const route = root + "/" + assemblyHref(vid, a.id);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  const host = p.locator(".part-model-canvas");
  const settle = async (n) =>
    p.waitForFunction((n) => {
      let e = document.querySelector(".part-model-canvas");
      return (
        e?.dataset.selectionState === "ready" &&
        e.dataset.visibleInstances === String(n)
      );
    }, n);
  const shot = async (name) => {
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/radiator-" + name + ".png" });
  };
  try {
    await p.goto(route);
    await settle(257);
    console.log("radiator overview 257/281");
    await shot("assembled-desktop");
    await p.locator('[data-isolate-group="motor"]').click();
    await settle(18);
    await p.locator("#assembly-disassemble").click();
    await shot("motor-exploded");
    await p.locator('[data-isolate-group="core_tubes"]').click();
    await settle(70);
    await shot("tubes-exploded");
    await p.locator('[data-isolate-group="core_fins"]').click();
    await settle(69);
    await shot("fins-exploded");
    await p.locator("#assembly-overview").click();
    await settle(257);
    await p.setViewportSize({ width: 390, height: 844 });
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await p.locator('[data-isolate-group="fan"]').click();
    await settle(7);
    await p.locator("#assembly-disassemble").click();
    await shot("fan-mobile");
    await p.goto(
      root + "/" + partHref(vid, "engine.cooling.radiator_fan_wheel"),
    );
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    await shot("fan-individual-mobile");
    await p.goto(root + "/" + assemblyHref(vid, "coolant_reservoir"));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    assert.equal(await host.getAttribute("data-visible-instances"), "7");
    await shot("reserve-mobile");
    await p.locator("#assembly-disassemble").click();
    await p.waitForSelector('.part-model-canvas[data-explode="1"]');
    await shot("reserve-exploded-mobile");
    await p.evaluate(() => navigator.serviceWorker.ready);
    await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
    await p.context().setOffline(true);
    await p.goto(route);
    await settle(257);
    await p.locator('[data-isolate-group="motor"]').click();
    await settle(18);
    await p.context().setOffline(false);
    assert.deepEqual(errors, []);
    console.log("radiator and reservoir assemblies verified incl offline");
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
