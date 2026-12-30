import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  getAssembly,
  assemblyHref,
} from "./vehicle-registry.js";
const a = getAssembly(vid, "engine_bay");
assert.equal(a.initialVisible.length, 565);
assert(
  !a.initialVisible.some(
    (id) => id.startsWith("coolant_reservoir/") && id.includes("hose"),
  ),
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
  const p = await browser.newPage({ viewport: { width: 1360, height: 1000 } });
  p.setDefaultTimeout(180000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  const route = root + "/" + assemblyHref(vid, a.id);
  const settle = (n) =>
    p.waitForFunction((n) => {
      const el = document.querySelector(".part-model-canvas");
      return (
        el?.dataset.selectionState === "ready" &&
        Number(el.dataset.visibleInstances) === n
      );
    }, n);
  await p.goto(route);
  await settle(565);
  assert.equal(
    await p
      .locator('[data-instance-check="coolant_reservoir/reserve_hose"]')
      .isChecked(),
    false,
  );
  if (process.env.DOCS === "1")
    await p.screenshot({ path: "docs/engine-bay-final-overview-desktop.png" });
  await p.locator('[data-isolate-section="coolant_reservoir"]').click();
  await settle(7);
  assert(
    await p
      .locator('[data-instance-check="coolant_reservoir/reserve_hose"]')
      .isChecked(),
  );
  await p.locator("#assembly-overview").click();
  await settle(565);
  await p.setViewportSize({ width: 390, height: 844 });
  assert(
    await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  );
  await p.evaluate(() => navigator.serviceWorker.ready);
  await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await p.context().setOffline(true);
  await p.goto(route);
  await settle(565);
  await p.context().setOffline(false);
  console.log(
    "Corrected 565-instance overview, 7-part reservoir section, restored overview, mobile layout and offline reload OK",
  );
} finally {
  await browser.close();
}
