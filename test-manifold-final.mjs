import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  getAssembly,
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
const cases = [
  ["intake_manifold", "manifold", 13, "engine.air.manifold_intake_casting"],
  [
    "exhaust_manifold",
    "casting",
    14,
    "engine.exhaust.manifold_exhaust_casting",
  ],
  ["throttle_body", "butterfly", 8, "engine.air.manifold_butterfly_plate"],
  ["fuel_delivery", "injectors", 12, "engine.fuel.manifold_injector_body"],
];
try {
  const p = await b.newPage({ viewport: { width: 1360, height: 1000 } });
  p.setDefaultTimeout(180000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173",
    host = p.locator(".part-model-canvas");
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  for (const [id, group, count, part] of cases) {
    const q = getAssembly(vid, id),
      n = q.groups.reduce((x, g) => x + g.instances.length, 0);
    await p.goto(root + "/" + assemblyHref(vid, id));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    assert.equal(await host.getAttribute("data-visible-instances"), String(n));
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/manifold-final-" + id + ".png" });
    await p.locator('[data-isolate-group="' + group + '"]').click();
    assert.equal(
      await host.getAttribute("data-visible-instances"),
      String(count),
    );
    await p.locator("#assembly-disassemble").click();
    assert.equal(await host.getAttribute("data-explode"), "1");
    await p.locator("#assembly-show-all").click();
    assert.equal(await host.getAttribute("data-visible-instances"), String(n));
    await p.setViewportSize({ width: 390, height: 844 });
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await p.goto(root + "/" + partHref(vid, part));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    await p.setViewportSize({ width: 1360, height: 1000 });
    console.log(id, "verified on final build", n);
  }
  await p.goto(
    root + "/" + partHref(vid, "engine.air.manifold_throttle_gasket"),
  );
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await p.evaluate(() => navigator.serviceWorker.ready);
  await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await p.context().setOffline(true);
  await p.goto(root + "/" + assemblyHref(vid, "intake_manifold"));
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert.equal(await host.getAttribute("data-visible-instances"), "19");
  await p.context().setOffline(false);
  assert.deepEqual(errors, []);
  console.log(
    "Final four assemblies, direct parts, mobile and offline verified",
  );
} finally {
  await b.close();
}
