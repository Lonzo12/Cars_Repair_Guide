import assert from "node:assert/strict";
import { chromium } from "playwright";
import {
  getAssembly,
  getVehicle,
  assemblyInstances,
  assemblyHref,
  partHref,
  validateAssembly,
  DEFAULT_VEHICLE_ID as vid,
  filterParts,
} from "./vehicle-registry.js";

const cases = [{
 id: "power_steering_pump", slug: "power-steering-pump", count: 69, unique: 47,
 group: "vane_mechanism", groupCount: 17, hide: "housing", part: "engine.pspump.rotor",
}];
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || "/usr/bin/chromium",
  args: [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
  ],
});
try {
  for (const c of cases) {
    const a = getAssembly(vid, c.id),
      list = assemblyInstances(a),
      unique = new Set(list.map((i) => i.partId));
    assert.equal(validateAssembly(vid, a), c.count);
    assert.equal(unique.size, c.unique);
    assert.equal(
      getVehicle(vid).parts.filter((p) => p.id.startsWith("engine.pspump.")).length,
      47,
    );
    assert.equal(filterParts(getVehicle(vid), {query:"44313-22040"}).length,1);
    assert.equal(filterParts(getVehicle(vid), {group:"pspump"}).length,47);
    assert.equal(list.filter(i=>i.partId==="engine.pspump.vane").length,10);
    assert.equal(list.filter(i=>i.partId==="engine.pspump.housing_ring").length,2);
    assert.equal(validateAssembly(vid,getAssembly(vid,"power_steering_pump_core")),53);
    const relevant = new Set(
      getVehicle(vid)
        .parts.filter((p) => unique.has(p.id))
        .map((p) => p.asset.replace("public/", "")),
    );
    assert.equal(relevant.size, c.unique);
    const page = await browser.newPage({
      viewport: { width: 1360, height: 1000 },
    });
    page.setDefaultTimeout(180000);
    try {
      const requests = [],
        errors = [];
      page.on("pageerror", (e) => errors.push(e.stack || e.message));
      page.on("request", (req) => {
        const pathname = new URL(req.url()).pathname.replace(/^\//, "");
        if (relevant.has(pathname)) requests.push(req.url());
      });
      const root = process.env.TEST_URL || "http://127.0.0.1:4173",
        route = root + "/" + assemblyHref(vid, a.id),
        host = page.locator(".part-model-canvas"),
        canvas = host.locator("canvas");
      const ready = () =>
        page.waitForSelector('.part-model-canvas[data-part-state="ready"]');
      const visible = () => host.getAttribute("data-visible-instances");
      const shot = async (name) => {
        if (process.env.DOCS === "1")
          await page.screenshot({
            path: "docs/" + c.slug + "-" + name + ".png",
          });
      };
      await page.goto(root + "/#parts");
      await page.waitForSelector(".assembly-feature");
      assert.equal(requests.length, 0);
      await page
        .locator(".assembly-feature")
        .filter({ hasText: a.title })
        .click();
      await ready();
      assert.equal(
        await host.getAttribute("data-assembly-instances"),
        String(c.count),
      );
      assert.equal(await visible(), String(c.count));
      assert.equal(
        new Set(requests.map((u) => new URL(u).pathname)).size,
        c.unique,
      );
      assert.equal(requests.length, c.unique);
      console.log(c.id, "assembled and correct individual model requests");
      assert(requests.every((u) => /\?v=[a-f0-9]{64}$/.test(u)));
      await shot("assembled-desktop");
      const assembled = await canvas.screenshot();
      await page.locator("#assembly-disassemble").click();
      await page.waitForSelector('.part-model-canvas[data-explode="1"]');
      assert(!assembled.equals(await canvas.screenshot()));
      await shot("exploded-desktop");
      console.log(c.id, "exploded");
      const focus = page.locator('[data-isolate-group="' + c.group + '"]');
      await focus.click();
      assert.equal(await visible(), String(c.groupCount));
      assert.equal(await focus.getAttribute("aria-pressed"), "true");
      await shot("group-desktop");
      const individual = a.groups.find((g) => g.id === c.group).instances[0];
      await page.locator('[data-isolate="' + individual.id + '"]').click();
      assert.equal(await visible(), "1");
      await page.locator("#assembly-show-all").click();
      assert.equal(await visible(), String(c.count));
      await page.locator('[data-group-check="' + c.hide + '"]').uncheck();
      assert.equal(
        await visible(),
        String(
          c.count - a.groups.find((g) => g.id === c.hide).instances.length,
        ),
      );
      await page.locator("#assembly-assemble").click();
      await page.waitForSelector('.part-model-canvas[data-explode="0"]');
      await shot("open-desktop");
      await page.setViewportSize({ width: 390, height: 844 });
      await page.evaluate(() => scrollTo(0, 0));
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await focus.click();
      await page.locator("#assembly-disassemble").click();
      await page.waitForSelector('.part-model-canvas[data-explode="1"]');
      await shot("group-mobile");
      console.log(c.id, "group and mobile");
      await page.goto(root + "/" + partHref(vid, c.part));
      await ready();
      assert((await canvas.screenshot()).length > 2000);
      await shot("individual-mobile");
      await page.locator(".part-related", { hasText: a.title }).click();
      await ready();
      await page.evaluate(() => navigator.serviceWorker.ready);
      await page.waitForFunction(
        () => navigator.serviceWorker.controller !== null,
      );
      await page.context().setOffline(true);
      await page.goto(route);
      await ready();
      assert.equal(
        await host.getAttribute("data-assembly-instances"),
        String(c.count),
      );
      await page.locator('[data-isolate-group="' + c.group + '"]').click();
      assert.equal(await visible(), String(c.groupCount));
      await page.context().setOffline(false);
      await page.locator('[data-isolate-group="reservoir"]').click();
      assert.equal(await visible(), "13");
      await page.locator("#assembly-assemble").click();
      await shot("reservoir-mobile");
      await page.locator('[data-isolate-group="flow"]').click();
      assert.equal(await visible(), "8");
      await shot("flow-mobile");
      assert.deepEqual(errors, []);
      console.log(
        c.id +
          ": " +
          c.count +
          " instances, " +
          c.unique +
          " unique, explode, group isolate, individual, mobile and offline OK",
      );
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
}
