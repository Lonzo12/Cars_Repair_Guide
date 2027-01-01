// Isolated fixture build: one additional genuine GLB is copied under a
// test-only ID to exercise future catalogue-only assets. No fixture is
// written to the real app, repository or published dist.
import assert from "node:assert/strict";
import {
  cpSync,
  readFileSync,
  writeFileSync,
  mkdtempSync,
  rmSync,
  symlinkSync,
  copyFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, basename } from "node:path";
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { chromium } from "playwright";
import {
  DEFAULT_VEHICLE_ID as vid,
  partHref,
  catalogHref,
} from "./vehicle-registry.js";
import { corePartPaths } from "./model-assets.js";
const source = resolve(".");
const fixtureId = "engine.oil.test_fixture_optional";
const path = "parts/raum-5efe/optional-test-fixture.glb";
const tmp = mkdtempSync(join(tmpdir(), "raum-pack-test-"));
let browser, server;
try {
  cpSync(source, tmp, {
    recursive: true,
    filter: (p) =>
      ![".git", "node_modules", "dist", "docs"].includes(basename(p)),
  });
  symlinkSync(join(source, "node_modules"), join(tmp, "node_modules"), "dir");
  const target = join(tmp, "public", path);
  copyFileSync(
    join(source, "public/parts/raum-5efe/oil-filter-w68-3.glb"),
    target,
  );
  const sourceHash = createHash("sha256").update(readFileSync(target)).digest("hex");
  const mf = join(tmp, "model/parts/parts.json");
  const manifest = JSON.parse(readFileSync(mf, "utf8"));
  const n = manifest.parts.length;
  const core = corePartPaths.size;
  manifest.parts.push({
    ...manifest.parts[0],
    id: fixtureId,
    nameRu: "ТЕСТОВАЯ ДОПОЛНИТЕЛЬНАЯ МОДЕЛЬ",
    nameEn: "Test-only optional fixture",
    asset: "public/" + path,
    oemReference: null,
  });
  writeFileSync(mf, JSON.stringify(manifest));
  const vite = join(tmp, "node_modules/vite/bin/vite.js");
  const build = spawnSync(process.execPath, [vite, "build"], {
    cwd: tmp,
    encoding: "utf8",
  });
  if (build.status !== 0) throw new Error(build.stdout + "\n" + build.stderr);
  assert.equal(createHash("sha256").update(readFileSync(target)).digest("hex"), sourceHash);
  const hash = createHash("sha256").update(readFileSync(join(tmp, "dist", path))).digest("hex");
  const sw = readFileSync(join(tmp, "dist/sw.js"), "utf8");
  assert(
    !sw.includes(path),
    "catalogue-only fixture was incorrectly pre-cached",
  );
  server = spawn(
    process.execPath,
    [vite, "preview", "--host", "127.0.0.1", "--port", "4174"],
    { cwd: tmp, stdio: "ignore" },
  );
  const root = "http://127.0.0.1:4174";
  let ready = false;
  for (let i = 0; i < 30; i++) {
    try {
      const r = await fetch(root);
      if (r.ok) {
        ready = true;
        break;
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 300));
  }
  assert(ready, "fixture preview did not start");
  browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
    args: [
      "--enable-unsafe-swiftshader",
      "--use-gl=angle",
      "--use-angle=swiftshader",
    ],
  });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  page.setDefaultTimeout(180000);
  await page.goto(root + "/" + catalogHref(vid));
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.waitForFunction(
    ([core,n]) =>
      document
        .querySelector("#pack-status")
        ?.textContent.includes(core + " из " + (n + 1) + " моделей"),
    [core,n],
  );
  await page.locator("#parts-pack summary").click();
  assert(await page.locator("#pack-download").isEnabled());
  const requests = [];
  page.on("request", (r) => {
    if (r.url().includes("optional-test-fixture.glb")) requests.push(r.url());
  });
  await page.locator("#pack-download").click();
  await page.waitForFunction(
    (n) =>
      document
        .querySelector("#pack-status")
        ?.textContent.includes("Доступно офлайн: " + n + " из " + n),
    n + 1,
  );
  assert(
    requests.some((url) => url.endsWith("?v=" + hash)),
    "optional asset request must use its SHA-256 version",
  );
  assert(await page.locator("#pack-clear").isEnabled());
  await page.context().setOffline(true);
  await page.goto(root + "/" + partHref(vid, fixtureId));
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await page.locator(".part-back").click();
  await page.locator("#parts-pack summary").click();
  await page.locator("#pack-clear").click();
  await page.waitForFunction(
    ([core,n]) =>
      document
        .querySelector("#pack-status")
        ?.textContent.includes(core + " из " + (n + 1) + " моделей"),
    [core,n],
  );
  await page.goto(root + "/" + partHref(vid, fixtureId));
  await page.waitForSelector('.part-model-canvas[data-part-state="error"]');
  await page.goto(root + "/" + partHref(vid, "engine.oil.filter"));
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  // On-demand viewing alone also caches the version for offline; no pack click.
  await page.context().setOffline(false);
  await page.goto(root + "/" + partHref(vid, fixtureId));
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  await page.context().setOffline(true);
  await page.reload();
  await page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
  console.log(
    "Optional model omitted from precache, versioned download, verified offline view, selective clear, guide core retained, on-demand cache OK",
  );
} finally {
  await browser?.close();
  server?.kill();
  rmSync(tmp, { recursive: true, force: true });
}
