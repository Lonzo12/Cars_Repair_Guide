import { chromium } from "playwright";
import assert from "node:assert/strict";
import { guides } from "./guides.js";
import { Box3 } from "three";
import { raum, specs } from "./raum.js";
const { shell, frame } = raum();
const bounds = new Box3().setFromObject(shell);
const panels = new Box3().setFromObject(
  shell.children.find((o) => o.material.color.getHex() === 0xbec6ce),
);
const mm = (n) => Math.round(n * 1000);
assert.equal(mm(bounds.max.x - bounds.min.x), 4045);
assert.equal(mm(panels.max.z - panels.min.z), 1685);
assert.equal(mm(bounds.max.y - new Box3().setFromObject(frame).min.y), 1535);
assert.equal(mm(specs.base), 2520);
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: ["--enable-unsafe-swiftshader"],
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
  page.setDefaultTimeout(7500);
  await page.goto("http://localhost:4173");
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
    "6 guides, offline reload, saved state, rotation, mobile and desktop widths OK",
  );
} finally {
  await browser.close();
}
