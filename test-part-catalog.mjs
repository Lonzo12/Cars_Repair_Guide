import assert from "node:assert/strict";
import { chromium } from "playwright";
import { readFileSync, existsSync } from "node:fs";
import {
  DEFAULT_VEHICLE_ID as vid,
  getVehicle,
  getPart,
  filterParts,
  isContext,
  partAssetPath,
  partHref,
  catalogHref,
  parsePartsRoute,
  partGroups,
  partGroup,
} from "./vehicle-registry.js";
import { corePartPaths, listedPartPaths, modelUrl } from "./model-assets.js";
import { serviceParts } from "./service-scenes.js";
const v = getVehicle(vid);
const realCount = v.parts.filter((p) => !isContext(p)).length;
const allCount = v.parts.length;
const coreCount = v.parts.filter(p => corePartPaths.has(partAssetPath(vid,p.id))).length;
assert.equal(filterParts(v).length, realCount);
assert.equal(filterParts(v, { showContexts: true }).length, allCount);
assert.deepEqual(
  filterParts(v, { query: "1120111030" }).map((p) => p.id),
  ["engine.oil.head_cover"],
);
assert.deepEqual(
  filterParts(v, { query: "oil pressure switch" }).map((p) => p.id),
  ["engine.oil.pressure_switch"],
);
assert.equal(filterParts(v, { query: "неприсутствующая_деталь" }).length, 0);
assert.equal(getVehicle("constructor"), null);
assert.equal(parsePartsRoute("#part/%ZZ/x").type, "invalid");
for (const p of v.parts) {
  assert.equal(getPart(vid, p.id), p);
  assert(partGroups.includes(partGroup(p)));
  assert(existsSync("public/" + partAssetPath(vid, p.id)));
  if (serviceParts[p.id])
    assert.equal(
      "parts/raum-5efe/" + serviceParts[p.id].file,
      partAssetPath(vid, p.id),
    );
}
for (const path of corePartPaths) assert(listedPartPaths.has(path));
const sw = readFileSync("dist/sw.js", "utf8");
for (const path of corePartPaths)
  assert(sw.includes(path), "core model absent: " + path);
for (const path of listedPartPaths)
  if (!corePartPaths.has(path))
    assert(!sw.includes('url:"' + path + '"'), "optional precached: " + path);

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
  const errors = [],
    modelRequests = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("request", (r) => {
    if (/\.glb(?:\?|$)/.test(r.url())) modelRequests.push(r.url());
  });
  page.setDefaultTimeout(30000);
  const root = process.env.TEST_URL || "http://127.0.0.1:4173";
  const shot = async (name) => {
    if (process.env.DOCS === "1")
      await page.screenshot({ path: `docs/parts-catalog-${name}.png` });
  };
  await page.goto(root);
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.getByRole("link", { name: "Детали", exact: true }).click();
  await page.waitForSelector(".part-card");
  assert.equal(await page.locator(".part-card").count(), realCount);
  await page.waitForFunction(
    ([n,total]) =>
      document
        .querySelector("#pack-status")
        ?.textContent.includes(`${n} из ${total}`),
    [coreCount,allCount],
  );
  assert.equal(await page.locator("#pack-download").isDisabled(), coreCount===allCount);
  assert(await page.locator("#pack-clear").isDisabled());
  assert.equal(
    modelRequests.length,
    0,
    "catalogue list should not request GLBs",
  );
  await shot("list-mobile");
  const input = page.locator("#parts-search");
  await input.fill("1120111030");
  assert.equal(await page.locator(".part-card").count(), 1);
  assert.equal(
    await page.locator(".part-card h3").textContent(),
    "Клапанная крышка",
  );
  await input.fill("oil pressure switch");
  assert.equal(await page.locator(".part-card").count(), 1);
  await input.fill("engine.oil.head_cover_gasket");
  assert.equal(await page.locator(".part-card").count(), 1);
  await input.fill("неприсутствующая_деталь");
  assert.equal(await page.locator(".part-card").count(), 0);
  await page.getByRole("button", { name: "Сбросить фильтры" }).click();
  await page.locator('button[data-group="battery"]').click();
  assert.equal(
    await page.locator(".part-card").count(),
    filterParts(v, { group: "battery" }).length,
  );
  await page.locator('button[data-group="all"]').click();
  await page.locator("#parts-contexts").check();
  assert.equal(await page.locator(".part-card").count(), allCount);
  await page.locator("#parts-contexts").uncheck();
  await input.fill("1120111030");
  await page.locator(".part-card").click();
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  assert.equal(
    await page.locator(".part-detail-heading h1").textContent(),
    "Клапанная крышка",
  );
  assert.equal(modelRequests.length, 1);
  assert(modelRequests[0].endsWith("oil-cylinder-head-cover.glb"));
  assert((await page.locator(".part-source").count()) >= 1);
  assert((await page.locator(".part-related").count()) >= 1);
  assert(
    (await page.locator(".part-detail-info").textContent()).includes(
      "Размеры и ограничения",
    ),
  );
  await shot("detail-mobile");
  const canvas = page.locator(".part-model-canvas canvas");
  const before = await canvas.screenshot();
  const rect = await canvas.boundingBox();
  await page.mouse.move(rect.x + rect.width * 0.48, rect.y + rect.height * 0.5);
  await page.mouse.down();
  await page.mouse.move(
    rect.x + rect.width * 0.68,
    rect.y + rect.height * 0.58,
    { steps: 6 },
  );
  await page.mouse.up();
  assert(
    !before.equals(await canvas.screenshot()),
    "rotation must change view",
  );
  await page.locator(".part-view-controls button:first-child").click();
  assert(!before.equals(await canvas.screenshot()), "zoom changes view");
  await page.locator(".part-back").click();
  assert.equal(await page.locator("#parts-search").inputValue(), "1120111030");
  assert.equal(await page.locator(".part-card").count(), 1);
  await input.fill("");
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.evaluate(() => scrollTo(0, 0));
  await shot("list-desktop");
  await page.goto(root + "/" + partHref(vid, "engine.oil.filter"));
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await shot("detail-desktop");
  await page.context().setOffline(true);
  await page.reload();
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await page.locator(".part-back").click();
  await page.locator("#parts-search").fill("8353028020");
  assert.equal(await page.locator(".part-card").count(), 1);
  await page.locator(".part-card").click();
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  for (const width of [320, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      `detail overflow at ${width}`,
    );
    await page.locator(".part-back").click();
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      `list overflow at ${width}`,
    );
    await page.locator(".part-card").click();
    await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  }
  await page.evaluate(
    () =>
      (location.hash =
        "#part/" + encodeURIComponent("constructor") + "/missing"),
  );
  await page.waitForSelector('h1:text("Автомобиль не найден")');
  await page.evaluate(
    (id) => (location.hash = "#part/" + id + "/missing"),
    vid,
  );
  await page.waitForSelector('h1:text("Деталь не найдена")');
  await page.evaluate(() => (location.hash = "#part/%ZZ/x"));
  await page.waitForSelector('h1:text("Некорректный адрес каталога")');
  await page.evaluate(() => (location.hash = "#oil"));
  await page.waitForSelector('.scene[data-stage-state="ready"]');
  assert.equal(
    await page.locator("#step h2").textContent(),
    "Подготовьте автомобиль",
  );
  assert.deepEqual(errors, []);
  console.log(
    `Catalogue: ${realCount} parts, ${allCount - realCount} contexts, search, links, individual GLB, rotation, offline, four viewports and old guide OK`,
  );
} finally {
  await browser.close();
}
