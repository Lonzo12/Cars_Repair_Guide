import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  assemblyHref,
  partHref,
} from "./vehicle-registry.js";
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
    host = p.locator(".part-model-canvas"),
    canvas = host.locator("canvas");
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (m) => {
    if (m.type() === "error") console.log("console", m.text().slice(0, 300));
  });
  async function settle(n, batch) {
    await p.waitForFunction(
      ([n, batch]) => {
        const e = document.querySelector(".part-model-canvas");
        return (
          e?.dataset.selectionState === "ready" &&
          Number(e.dataset.visibleInstances) === n &&
          Number(e.dataset.renderCalls) > 0 &&
          (batch == null || Number(e.dataset.batchedVisible) === batch)
        );
      },
      [n, batch ?? null],
    );
    // settle on next rendered frame, render info reflects current selection
    await p.evaluate(
      () =>
        new Promise((r) =>
          requestAnimationFrame(() => requestAnimationFrame(r)),
        ),
    );
    return await host.evaluate((e) => ({
      visible: Number(e.dataset.visibleInstances),
      batched: Number(e.dataset.batchedVisible),
      avoided: Number(e.dataset.avoidedMeshDraws),
      calls: Number(e.dataset.renderCalls),
      triangles: Number(e.dataset.renderTriangles),
    }));
  }
  try {
    await p.goto(root + "/" + assemblyHref(vid, "radiator_module"));
    let stats = await settle(257, null);
    console.log("radiator overview", stats);
    assert(stats.batched > 200 && stats.avoided > 200);
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/instancing-radiator-desktop.png" });
    await p.locator('[data-isolate-group="core_tubes"]').click();
    const all = await settle(70, 70);
    console.log("70 flat tubes", all);
    assert(all.calls <= 2);
    const assembled = await canvas.screenshot();
    await p.locator("#assembly-disassemble").click();
    await p.waitForSelector('.part-model-canvas[data-explode="1"]');
    await p.evaluate(
      () =>
        new Promise((r) =>
          requestAnimationFrame(() => requestAnimationFrame(r)),
        ),
    );
    assert(!assembled.equals(await canvas.screenshot()));
    await p.locator('[data-isolate="tube_01"]').click();
    const one = await settle(1, 1);
    console.log("one tube", one);
    assert.equal(all.triangles, one.triangles * 70);
    assert.equal(all.calls, one.calls);
    await p.locator("#assembly-overview").click();
    stats = await settle(257, null);
    assert(stats.batched > 200);
    await p.locator("#assembly-show-all").click();
    stats = await settle(281, null);
    console.log("radiator all", stats);
    await p.setViewportSize({ width: 390, height: 844 });
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await p.goto(root + "/" + partHref(vid, "engine.cooling.radiator_tube"));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    assert((await canvas.screenshot()).length > 2000);
    await p.goto(root + "/" + assemblyHref(vid, "engine_core"));
    stats = await settle(56, null);
    console.log("engine overview", stats);
    await p.locator("#assembly-show-all").click();
    stats = await settle(479, null);
    console.log("engine all", stats);
    assert(stats.batched > 200 && stats.avoided > 200);
    if (process.env.DOCS === "1") {
      await p.setViewportSize({ width: 1360, height: 1000 });
      await p.screenshot({ path: "docs/instancing-engine-all.png" });
    }
    await p.locator('[data-isolate-section="oil_pump"]').click();
    stats = await settle(33, null);
    await p.locator('[data-isolate-group="oil_pump__rotors"]').click();
    await settle(8, null);
    await p.locator('[data-isolate="oil_pump/rotor-outer"]').click();
    await settle(1, null);
    await p.goto(root + "/" + partHref(vid, "engine.oilpump.rotor_outer"));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    await p.evaluate(() => navigator.serviceWorker.ready);
    await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
    await p.context().setOffline(true);
    await p.goto(root + "/" + assemblyHref(vid, "engine_core"));
    await settle(56, null);
    await p.context().setOffline(false);
    assert.deepEqual(errors, []);
    console.log(
      "Instancing preserves instance counts, transforms, isolate, direct route, offline and draw reduction",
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
