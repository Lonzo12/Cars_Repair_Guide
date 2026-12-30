import assert from "node:assert/strict";
import { chromium } from "playwright";
import { DEFAULT_VEHICLE_ID as vid, assemblyHref } from "./vehicle-registry.js";
const b = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  p.setDefaultTimeout(90000);
  const root = process.env.TEST_URL;
  p.on("pageerror", (e) => console.log("pageerror", e.message));
  p.on("console", (m) => {
    if (m.type() === "error") console.log("console", m.text().slice(0, 400));
  });
  await p.goto(root + "/#engine");
  console.log(
    "engine DOM",
    await p.locator("#motor").count(),
    await p.locator(".motor-bay-link").count(),
  );
  await p.waitForSelector(".motor-bay-link");
  assert.equal(
    await p.locator(".motor-bay-link").getAttribute("href"),
    assemblyHref(vid, "engine_bay"),
  );
  if (process.env.DOCS === "1")
    await p.screenshot({ path: "docs/engine-bay-old-link-mobile.png" });
  await p.locator(".motor-bay-link").click();
  await p.waitForFunction(() => {
    const e = document.querySelector(".part-model-canvas");
    return (
      e?.dataset.selectionState === "ready" &&
      e.dataset.visibleInstances === "526"
    );
  });
  console.log("Original engine link opens 526-instance engine bay");
} finally {
  await b.close();
}
