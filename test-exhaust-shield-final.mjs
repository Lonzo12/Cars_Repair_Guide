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
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  await p.goto(root + "/" + assemblyHref(vid, "exhaust_manifold"));
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  const host = p.locator(".part-model-canvas");
  assert.equal(await host.getAttribute("data-visible-instances"), "22");
  if (process.env.DOCS === "1")
    await p.screenshot({ path: "docs/manifold-final-exhaust-shield.png" });
  await p.locator('[data-isolate-group="shield"]').click();
  assert.equal(await host.getAttribute("data-visible-instances"), "5");
  await p.locator("#assembly-disassemble").click();
  assert.equal(await host.getAttribute("data-explode"), "1");
  await p.goto(
    root + "/" + partHref(vid, "engine.exhaust.manifold_heat_shield"),
  );
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert((await host.locator("canvas").screenshot()).length > 2000);
  if (process.env.DOCS === "1")
    await p.screenshot({ path: "docs/manifold-final-shield-individual.png" });
  console.log(
    "Tapered ventilated heat shield: assembly, isolation and individual GLB verified",
  );
} finally {
  await b.close();
}
