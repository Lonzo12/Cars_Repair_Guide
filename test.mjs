import { chromium } from "playwright";
import assert from "node:assert/strict";
import { guides } from "./guides.js";
import { Box3, Vector3 } from "three";
import { raum, specs } from "./raum.js";
const { shell, frame, parts, hinge } = raum();
const bounds = new Box3().setFromObject(shell);
// Painted mirrors extend beyond the catalogue width. Measure below the belt.
const panels = new Box3();
const v = new Vector3();
for (const mesh of shell.children.filter((o) => o.isMesh)) {
  const p = mesh.geometry.attributes.position;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    if (v.y < 0.95) panels.expandByPoint(v);
  }
}
for (const root of [frame, shell, ...Object.values(parts)]) {
  root.traverse((m) => {
    if (!m.isMesh) return;
    m.geometry.computeBoundingBox();
    const box = m.geometry.boundingBox;
    assert(box.min.toArray().concat(box.max.toArray()).every(Number.isFinite));
    assert(box.min.x >= -2.023 && box.max.x <= 2.023 && box.max.y < 1.536);
  });
}
assert(
  parts.filter.position.x > parts.battery.position.x &&
    parts.filter.position.z > 0,
);
const tip = new Vector3(-2, 0.77, 0).sub(hinge.position);
hinge.rotation.z = -1.17;
assert(hinge.localToWorld(tip).y > 1.6);
hinge.rotation.z = 0;
const mm = (n) => Math.round(n * 1000);
assert.equal(mm(bounds.max.x - bounds.min.x), 4045);
assert.equal(mm(panels.max.z - panels.min.z), 1685);
assert.equal(mm(bounds.max.y - new Box3().setFromObject(frame).min.y), 1535);
assert.equal(mm(specs.base), 2520);
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
  });
  const errors = [];
  page.on("pageerror", (e) => {
    console.error(e);
    errors.push(e);
  });
  // Software WebGL in headless CI can take longer to build the complete vehicle.
  page.setDefaultTimeout(30000);
  await page.goto(process.env.TEST_URL || "http://127.0.0.1:4173");
  const shot = async (name) => {
    if (process.env.DOCS)
      await page.screenshot({ path: "docs/" + name + ".png" });
  };
  await page.evaluate(() => document.fonts.ready);
  await shot("catalog");
  await page.tap("#choose");
  await page.tap(".vehicle");
  await page.fill("input", "масла");
  assert.equal(await page.locator("article").count(), 1);
  await page.tap(".save");
  await page.tap("nav a:last-child");
  await page.waitForSelector('h2:text("Избранное")');
  assert.equal(await page.locator("article").count(), 1);
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => true));
  await page.context().setOffline(true);
  await page.reload();
  await page.tap(".motor-open");
  await page.waitForSelector(".motor-canvas[data-ready=true]", {
    timeout: 30000,
  });
  await shot("engine");
  const motorCanvas = page.locator(".motor-canvas canvas");
  const start = await motorCanvas.screenshot();
  for (const name of ["Ремень", "Впуск", "Выпуск", "Сверху"]) {
    const control = page.getByRole("button", { name, exact: true });
    await control.tap();
    assert.equal(await control.getAttribute("aria-pressed"), "true");
    assert(!start.equals(await motorCanvas.screenshot()));
  }
  await page.tap(".motor-zoom button:last-child");
  await page.tap(".motor-zoom button:first-child");
  assert(!start.equals(await motorCanvas.screenshot()));
  await page.tap(".motor-back");
  await page.tap("nav a:last-child");
  await page.waitForSelector('h2:text("Избранное")');
  await page.tap("article a");
  await page.waitForSelector("canvas");
  await page.waitForTimeout(600);
  await shot("model");
  const canvas = page.locator("canvas");
  const before = await canvas.screenshot();
  await page.mouse.move(145, 350);
  await page.mouse.down();
  await page.mouse.move(250, 390, { steps: 5 });
  await page.mouse.up();
  assert(!before.equals(await canvas.screenshot()));
  await page.tap(".modes button:nth-child(2)");
  await page.waitForTimeout(300);
  await shot("inside");
  await page.tap(".modes button:nth-child(3)");
  await page.waitForSelector(".viewer.cabin");
  await page.waitForTimeout(350);
  await shot("cabin");
  await page.tap(".modes button:nth-child(4)");
  await page.waitForSelector(".viewer.engine");
  await page.waitForTimeout(400);
  await shot("motor");
  assert(!before.equals(await canvas.screenshot()));
  await page.tap(".modes button:last-child");
  assert.equal(await page.textContent(".modes .active"), "Деталь");
  await page.tap("#next");
  await page.reload();
  await page.waitForSelector('#step strong:text("ШАГ 2")');
  await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
  await shot("steps");
  for (const [id, , , , , , steps] of guides) {
    await page.evaluate((id) => (location.hash = id), id);
    await page.waitForSelector('.title [data-id="' + id + '"]');
    await page.waitForSelector("canvas");
    for (let i = id === "oil" ? 1 : 0; i < steps.length; i++) {
      assert.equal(await page.textContent("#step h2"), steps[i][0]);
      await page.tap("#next");
    }
    assert.equal(await page.textContent("#step h2"), "Работа завершена");
  }
  await page.tap(".logo");
  await page.waitForSelector(".hero");
  for (const width of [320, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  assert.deepEqual(errors, []);
  console.log(
    `${guides.length} guides, offline reload, saved state, rotation, mobile and desktop widths OK`,
  );
} finally {
  await browser.close();
}
