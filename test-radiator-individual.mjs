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
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  p.setDefaultTimeout(180000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  for (const name of ["tube", "fin_strip", "header_plate"]) {
    await p.goto(root + "/" + partHref(vid, "engine.cooling.radiator_" + name));
    await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
    assert(
      (await p.locator(".part-model-canvas canvas").screenshot()).length > 2000,
    );
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/radiator-individual-" + name + ".png" });
  }
  console.log(
    "Tube, fin strip and header plate direct models verified on mobile",
  );
} finally {
  await b.close();
}
