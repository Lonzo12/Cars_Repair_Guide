import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  assemblyHref,
  partHref,
} from "./vehicle-registry.js";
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
  p.on("console", (msg) => {
    if (msg.type() === "error" || msg.type() === "warning")
      console.log("console", msg.type(), msg.text().slice(0, 400));
  });
  p.on("pageerror", (e) => console.log("pageerror", e.message));
  p.on("requestfailed", (r) =>
    console.log("failed", r.url(), r.failure()?.errorText),
  );
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  const route = root + "/" + assemblyHref(vid, "engine_core");
  async function wait(n) {
    await p.waitForFunction((n) => {
      const e = document.querySelector(".part-model-canvas");
      return (
        e?.dataset.selectionState === "ready" &&
        e.dataset.visibleInstances === String(n)
      );
    }, n);
  }
  try {
    await p.goto(route);
    await wait(56);
    console.log("overview");
    await p.locator("#assembly-show-all").click();
    await wait(479);
    console.log("all 479 loaded");
    await p.locator("#assembly-overview").click();
    await wait(56);
    await p.setViewportSize({ width: 390, height: 844 });
    await p.locator('[data-isolate-section="oil_pump"]').click();
    await wait(33);
    await p.locator('[data-isolate-group="oil_pump__rotors"]').click();
    await wait(8);
    await p.locator('[data-isolate="oil_pump/rotor-outer"]').click();
    await wait(1);
    console.log("rotor isolated after full load");
    await p.goto(root + "/" + partHref(vid, "engine.oilpump.rotor_outer"));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    console.log("independent rotor ready");
    await p.evaluate(() => navigator.serviceWorker.ready);
    await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
    await p.context().setOffline(true);
    await p.goto(route);
    await wait(56);
    console.log("offline overview ready");
    await p.locator('[data-isolate-section="timing_drive"]').click();
    await wait(53);
    console.log("offline timing group ready");
    await p.context().setOffline(false);
    await p.goto(root + "/#engine");
    await p.waitForSelector(".motor-assembly-link");
    await p.locator(".motor-assembly-link").click();
    await wait(56);
    console.log("original engine link ready");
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
  await browser.close();
}
