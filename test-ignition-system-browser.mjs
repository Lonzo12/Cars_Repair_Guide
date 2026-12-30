import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  assemblyHref,
  partHref,
} from "./vehicle-registry.js";
const b = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
const root = process.env.TEST_URL || "http://127.0.0.1:4173";
try {
  const p = await b.newPage({ viewport: { width: 1360, height: 1000 } });
  p.setDefaultTimeout(180000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  const host = p.locator(".part-model-canvas");
  const ready = async (n, progressive = false) =>
    p.waitForFunction(
      ({ n, progressive }) => {
        const e = document.querySelector(".part-model-canvas");
        return (
          e?.dataset[progressive ? "selectionState" : "partState"] ===
            "ready" && +e.dataset.visibleInstances === n
        );
      },
      { n, progressive },
    );
  const shot = async (n) => {
    if (process.env.DOCS === "1")
      await p.screenshot({ path: "docs/" + n + ".png" });
  };
  await p.goto(root + "/" + assemblyHref(vid, "ignition_system"));
  await ready(26);
  await shot("ignition-system-assembled-desktop");
  const a = await host.locator("canvas").screenshot();
  await p.locator("#assembly-disassemble").click();
  await p.waitForSelector('.part-model-canvas[data-explode="1"]');
  assert(!a.equals(await host.locator("canvas").screenshot()));
  await shot("ignition-system-exploded-desktop");
  await p.locator('[data-isolate-group="coils"]').click();
  await ready(6);
  await p.locator('[data-isolate="coil-14"]').click();
  await ready(1);
  await p.goto(root + "/" + partHref(vid, "engine.ignition.coil_14"));
  await p.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert((await host.locator("canvas").screenshot()).length > 2000);
  await p.goto(root + "/" + assemblyHref(vid, "ignition_on_head"));
  await ready(27);
  await shot("ignition-on-head-desktop");
  await p.setViewportSize({ width: 390, height: 844 });
  assert(
    await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  );
  await shot("ignition-on-head-mobile");
  await p.evaluate(() => navigator.serviceWorker.ready);
  await p.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await p.context().setOffline(true);
  await p.goto(root + "/" + assemblyHref(vid, "ignition_on_head"));
  await ready(27);
  await p.context().setOffline(false);
  await p.setViewportSize({ width: 1200, height: 900 });
  await p.goto(root + "/" + assemblyHref(vid, "engine_bay"));
  await ready(655, true);
  await shot("ignition-engine-bay-desktop");
  await p.locator('[data-isolate-section="ignition_system"]').click();
  await ready(26, true);
  await shot("ignition-engine-bay-isolated-desktop");
  assert.equal(
    await p
      .locator(".assembly-section")
      .filter({ has: p.locator('[data-isolate-section="ignition_system"]') })
      .locator(".assembly-shared-parts a")
      .count(),
    4,
  );
  const section = p
    .locator(".assembly-section")
    .filter({ has: p.locator('[data-isolate-section="ignition_system"]') });
  const shared = section.locator(".assembly-shared-row");
  assert.equal(await shared.count(), 4);
  assert.deepEqual(
    (await shared.locator("a").allTextContents()).map((t) => t.trim()),
    [
      "Свеча цилиндра №1",
      "Свеча цилиндра №2",
      "Свеча цилиндра №3",
      "Свеча цилиндра №4",
    ],
  );
  await shared.first().locator("button").click();
  await ready(1, true);
  await section.locator('[data-isolate-section="ignition_system"]').click();
  await ready(26, true);
  await p.locator("#assembly-show-all").click();
  await ready(1422, true);
  await p.locator("#assembly-overview").click();
  await ready(655, true);
  await p.goto(root + "/#ignition");
  await p.waitForSelector(
    '.scene[data-stage-state="ready"][data-stage-instances="27"]',
  );
  assert.equal(
    await p.locator(".stage-assembly-link").getAttribute("href"),
    assemblyHref(vid, "ignition_on_head"),
  );
  await shot("ignition-guide-overview-desktop");
  await p.locator(".stage-assembly-link").click();
  await ready(27);
  assert.deepEqual(errors, []);
  console.log(
    "IGNITION_SYSTEM_BROWSER_PASS: 26/27 assembly, explosion, coil direct, mobile/offline, all 1422, section shared plugs, guide link",
  );
} finally {
  await b.close();
}
