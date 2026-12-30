import { chromium } from "playwright";
import assert from "node:assert/strict";
import {
  serviceParts,
  oilScenes,
  airScenes,
  batteryScenes,
  wiperScenes,
  lampScenes,
  washerScenes,
  getStepScene,
} from "./service-scenes.js";
import { guides } from "./guides.js";
import { existsSync } from "node:fs";

assert.equal(oilScenes.length, guides.find((g) => g[0] === "oil")[6].length);
assert.equal(airScenes.length, guides.find((g) => g[0] === "filter")[6].length);
assert.equal(
  batteryScenes.length,
  guides.find((g) => g[0] === "battery")[6].length,
);
assert.equal(
  wiperScenes.length,
  guides.find((g) => g[0] === "wiper")[6].length,
);
for (const spec of [
  ...oilScenes,
  ...airScenes,
  ...batteryScenes,
  ...wiperScenes,
  ...lampScenes,
  ...washerScenes,
])
  for (const id of spec.ids || []) {
    assert(serviceParts[id]);
    assert(existsSync("public/parts/raum-5efe/" + serviceParts[id].file));
  }
assert.equal(getStepScene("unimplemented", 0), null);
assert.equal(
  washerScenes.length,
  guides.find((g) => g[0] === "washer")[6].length,
);
const washerNozzle = "body.washer.nozzle";
const repairHose = "body.washer.repair_hose";
assert.equal(washerScenes[1].instances[washerNozzle].length, 2);
assert.equal(washerScenes[2].instances[repairHose].length, 2);
assert(
  washerScenes[2].motion.items[repairHose + "#2"].segments[0].offset[0] < 0,
);
assert(!washerScenes[2].motion.items[repairHose + "#1"]);
assert.equal(
  washerScenes[2].motion.items[repairHose + "#2"].segments[0].to,
  washerScenes[2].motion.items["context.washer.brush"].segments[0].from,
);
assert.equal(lampScenes.length, guides.find((g) => g[0] === "lamp")[6].length);
const lampAccess = lampScenes[1].motion.items,
  lampInstall = lampScenes[3].motion.items,
  lampChange = lampScenes[2].motion.items;
const lampConnector = "electric.headlamp.connector",
  lampBoot = "electric.headlamp.boot",
  lampSpring = "electric.headlamp.spring",
  lampBulb = "electric.headlamp.h4";
assert.equal(
  lampAccess[lampConnector].segments.at(-1).to,
  lampAccess[lampBoot].segments[0].from,
);
assert.equal(
  lampInstall[lampBoot].segments.at(-1).to,
  lampInstall[lampConnector].segments[0].from,
);
assert.equal(
  lampChange[lampSpring].segments[0].to,
  lampChange[lampBulb].segments[0].from,
);
assert.equal(
  lampChange[lampBulb].segments.at(-1).to,
  lampChange[lampSpring].segments.at(-1).from,
);
assert(lampChange[lampBulb].segments[0].offset[1] < -0.06);
assert.equal(
  lampChange[lampBulb].segments[0].offset[1],
  -lampChange[lampBulb].segments[1].offset[1],
);
const wRemove = wiperScenes[2].motion.items,
  wInstall = wiperScenes[3].motion.items;
assert.equal(
  wRemove["body.wiper.frame_rh"].segments[0].rotation[2],
  Math.PI / 2,
);
assert.equal(wRemove["body.wiper.tab"].segments[0].from, 0.28);
assert.equal(wRemove["body.wiper.adapter"].segments[0].from, 0.45);
assert.equal(
  wInstall["body.wiper.frame_rh"].segments.at(-1).rotation[2],
  -Math.PI / 2,
);
// Safe visual order and vertically clearing a post before moving aside.
const remove = batteryScenes[2].motion.items,
  install = batteryScenes[4].motion.items;
const neg = "electric.battery.negative",
  pos = "electric.battery.positive",
  cover = "electric.battery.cover";
assert.equal(remove[neg].segments.at(-1).to, remove[cover].segments[0].from);
assert.equal(remove[cover].segments.at(-1).to, remove[pos].segments[0].from);
assert.equal(install[pos].segments.at(-1).to, install[cover].segments[0].from);
assert.equal(install[cover].segments.at(-1).to, install[neg].segments[0].from);
for (const key of [neg, pos, cover]) {
  assert.equal(remove[key].segments[0].offset[0], 0);
  assert(remove[key].segments[0].offset[1] > 0.025);
  assert.equal(install[key].segments.at(-1).offset[0], 0);
  assert(install[key].segments.at(-1).offset[1] < -0.025);
  const total = [0, 0, 0];
  for (const seg of [...remove[key].segments, ...install[key].segments])
    seg.offset.forEach((v, i) => (total[i] += v));
  assert(total.every((x) => Math.abs(x) < 1e-9));
}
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
  page.setDefaultTimeout(30000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") console.log("console", m.text());
  });
  const batteryOnly = process.env.BATTERY_ONLY === "1";
  const wiperOnly = process.env.WIPER_ONLY === "1";
  const lampOnly = process.env.LAMP_ONLY === "1";
  const washerOnly = process.env.WASHER_ONLY === "1";
  await page.goto(
    `http://127.0.0.1:4173/#${washerOnly ? "washer" : lampOnly ? "lamp" : wiperOnly ? "wiper" : batteryOnly ? "battery" : "oil"}`,
  );
  if (!batteryOnly && !wiperOnly && !lampOnly && !washerOnly) {
    await page.waitForSelector(".modes button:last-child");
    assert.equal(
      await page.locator("#step h2").textContent(),
      guides.find((g) => g[0] === "oil")[6][0][0],
    );
    await page.locator("#next").click();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-parts"),
      "engine.oil.filler_cap,engine.oil.filler_gasket",
    );
    await page.locator('[data-part="engine.oil.filler_cap"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filler_cap"]',
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-cap.png" });
    await page.locator('[data-part="engine.oil.filler_gasket"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filler_gasket"]',
    );
    await page.locator("#next").click();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-parts"),
      "engine.oil.pan,engine.oil.drain_plug,engine.oil.drain_washer",
    );
    await page.waitForSelector('.scene[data-stage-focus="drain_boss"]');
    const drainStart = await page.locator(".scene canvas").screenshot();
    await page.locator("#stage-progress").fill("100");
    await page.waitForSelector('.scene[data-stage-motion="1"]');
    assert(
      !drainStart.equals(await page.locator(".scene canvas").screenshot()),
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-drain.png" });
    await page.locator('[data-part="engine.oil.pan"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.pan"]',
    );
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-focus"),
      null,
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-pan.png" });
    await page.locator('[data-part="engine.oil.drain_washer"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.drain_washer"]',
    );
    const one = await page.locator(".scene canvas").screenshot();
    await page.locator('[data-part="engine.oil.drain_plug"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.drain_plug"]',
    );
    assert(!one.equals(await page.locator(".scene canvas").screenshot()));
    await page.locator("#next").click();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    assert(
      (await page.locator(".scene").getAttribute("data-stage-parts")).includes(
        "engine.oil.filter",
      ),
    );
    await page.locator('[data-part="engine.oil.filter"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.filter"]',
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-filter.png" });
    await page.evaluate(async () => {
      await navigator.serviceWorker.ready;
    });
    await page.waitForFunction(
      () => navigator.serviceWorker.controller !== null,
    );
    await page.context().setOffline(true);
    await page.reload();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    assert(
      (await page.locator(".scene").getAttribute("data-stage-parts")).includes(
        "engine.oil.filter",
      ),
    );
    await page.locator(".modes button:last-child").click();
    assert.equal(await page.locator(".modes .active").textContent(), "Деталь");
    await page.locator("#step-visual .stage-open").click();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator("#next").click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_gauge,engine.oil.level_guide"]',
    );
    const dipstickStart = await page.locator(".scene canvas").screenshot();
    await page.locator(".stage-play").click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-motion="1"]',
    );
    assert(
      !dipstickStart.equals(await page.locator(".scene canvas").screenshot()),
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-dipstick.png" });
    await page.locator("#stage-progress").fill("0");
    await page.waitForSelector('.scene[data-stage-motion="0"]');
    await page.locator('[data-part="engine.oil.level_guide"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_guide"]',
    );
    assert(await page.locator(".stage-motion").isHidden());
    await page.locator('[data-part="engine.oil.level_gauge"]').click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-parts="engine.oil.level_gauge"]',
    );
    await page.locator(".stage-focus").click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-focus="illustrative_level_mark"]',
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-marks.png" });
    await page.locator("#next").click();
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
    // The air-cleaner assets must already be available from the same offline PWA.
    await page.evaluate(() => {
      location.hash = "filter";
    });
    const airParts = airScenes[1].ids.join(","),
      fullAirParts = airScenes[0].ids.join(",");
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${fullAirParts}"]`,
    );
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "10",
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-intake.png" });
    for (const key of [
      "engine.air.hose",
      "engine.air.hose_clamp",
      "engine.air.inlet",
      "engine.air.resonator",
    ]) {
      await page.locator(`[data-part="${key}"]`).click();
      await page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${key}"]`,
      );
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
    }
    await page.locator("#next").click();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-air-closed.png" });
    const closed = await page.locator(".scene canvas").screenshot();
    await page.locator("#stage-progress").fill("35");
    await page.waitForSelector('.scene[data-stage-motion="0.35"]');
    const unclipped = await page.locator(".scene canvas").screenshot();
    assert(!closed.equals(unclipped));
    await page.locator("#stage-progress").fill("100");
    await page.waitForSelector('.scene[data-stage-motion="1"]');
    assert(!unclipped.equals(await page.locator(".scene canvas").screenshot()));
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-air-open.png" });
    await page.locator("#next").click();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
    );
    const beforeLift = await page.locator(".scene canvas").screenshot();
    await page.locator(".stage-play").click();
    await page.waitForSelector(
      '.scene[data-stage-state="ready"][data-stage-motion="1"]',
    );
    assert(
      !beforeLift.equals(await page.locator(".scene canvas").screenshot()),
    );
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-air-remove.png" });
    for (const key of [
      "engine.air.clip",
      "engine.air.cap",
      "engine.air.case",
      "engine.air.filter",
    ]) {
      await page.locator(`[data-part="${key}"]`).click();
      await page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${key}"]`,
      );
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
    }
    if (process.env.DOCS === "1")
      await page
        .locator(".viewer")
        .screenshot({ path: "docs/parts-stage-air-filter.png" });
    await page.locator("#next").click();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${airParts}"]`,
    );
    await page.locator("#stage-progress").fill("40");
    await page.waitForSelector('.scene[data-stage-motion="0.4"]');
    await page.locator("#stage-progress").fill("100");
    await page.waitForSelector('.scene[data-stage-motion="1"]');
    await page.locator("#next").click();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${fullAirParts}"]`,
    );
    await page.reload();
    await page.waitForSelector(
      `.scene[data-stage-state="ready"][data-stage-parts="${fullAirParts}"]`,
    );
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
  } else {
    await page.waitForSelector('.scene[data-stage-state="ready"]');
    await page.evaluate(async () => {
      await navigator.serviceWorker.ready;
    });
    await page.waitForFunction(
      () => navigator.serviceWorker.controller !== null,
    );
    await page.context().setOffline(true);
    await page.reload();
  }
  if (!wiperOnly && !lampOnly && !washerOnly) {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => {
      location.hash = "battery";
    });
    const ready = async (ids) => {
      await page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${ids.join(",")}"]`,
      );
    };
    const screenshot = async (name) => {
      if (process.env.DOCS === "1")
        await page
          .locator(".viewer")
          .screenshot({ path: `docs/parts-stage-${name}.png` });
    };
    const slide = async (v) => {
      await page.locator("#stage-progress").fill(String(v));
      await page.waitForSelector(`.scene[data-stage-motion="${v / 100}"]`);
      return page.locator(".scene canvas").screenshot();
    };
    await ready(batteryScenes[0].ids);
    await screenshot("battery");
    await page.locator("#next").click();
    await ready(batteryScenes[1].ids);
    for (const key of [neg, pos, cover]) {
      await page.locator(`[data-part="${key}"]`).click();
      await ready([key]);
    }
    await page.locator("#next").click();
    await ready(batteryScenes[2].ids);
    await page.waitForSelector('.scene[data-stage-focus="_post"]');
    const connected = await page.locator(".scene canvas").screenshot();
    const liftNeg = await slide(18);
    assert(!connected.equals(liftNeg));
    const negativeOff = await slide(36);
    assert(!liftNeg.equals(negativeOff));
    await screenshot("battery-minus-off");
    const capOff = await slide(61);
    assert(!negativeOff.equals(capOff));
    const terminalsOff = await slide(100);
    assert(!capOff.equals(terminalsOff));
    await screenshot("battery-disconnected");
    await page.locator("#next").click();
    await ready(batteryScenes[3].ids);
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "7",
    );
    const raised = await page.locator(".scene canvas").screenshot();
    await screenshot("battery-mount-exploded");
    const seated = await slide(40);
    assert(!raised.equals(seated));
    const secured = await slide(100);
    assert(!seated.equals(secured));
    await screenshot("battery-secured");
    for (const key of [
      "electric.battery.tray",
      "electric.battery.hold_down",
      "electric.battery.rod_a",
      "electric.battery.rod_b",
      "electric.battery.nut",
    ]) {
      await page.locator(`[data-part="${key}"]`).click();
      await ready([key]);
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
    }
    await page.locator("#next").click();
    await ready(batteryScenes[4].ids);
    await page.waitForSelector('.scene[data-stage-focus="_post"]');
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "10",
    );
    const disconnected = await page.locator(".scene canvas").screenshot();
    const positiveOn = await slide(36);
    assert(!disconnected.equals(positiveOn));
    await screenshot("battery-plus-on");
    const insulated = await slide(63);
    assert(!positiveOn.equals(insulated));
    const allOn = await slide(100);
    assert(!insulated.equals(allOn));
    await screenshot("battery-connected");
    await page.reload();
    await ready(batteryScenes[4].ids);
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
  }
  if (!batteryOnly && !lampOnly && !washerOnly) {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => {
      location.hash = "wiper";
    });
    const ready = async (ids) => {
      await page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${ids.join(",")}"]`,
      );
    };
    const shot = async (name) => {
      if (process.env.DOCS === "1")
        await page
          .locator(".viewer")
          .screenshot({ path: `docs/parts-stage-${name}.png` });
    };
    const slide = async (v) => {
      await page.locator("#stage-progress").fill(String(v));
      await page.waitForSelector(`.scene[data-stage-motion="${v / 100}"]`);
      return page.locator(".scene canvas").screenshot();
    };
    await ready(wiperScenes[0].ids);
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "18",
    );
    await shot("wiper-comparison");
    for (const key of wiperScenes[0].ids) {
      await page.locator(`[data-part="${key}"]`).click();
      await ready([key]);
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
    }
    await page.locator("#next").click();
    await ready(wiperScenes[1].ids);
    await shot("wiper-protection");
    await page.locator('[data-part="context.wiper.protection"]').click();
    await ready(["context.wiper.protection"]);
    await page.locator("#next").click();
    await ready(wiperScenes[2].ids);
    await page.waitForSelector('.scene[data-stage-focus="j_hook"]');
    const locked = await page.locator(".scene canvas").screenshot();
    const pivoted = await slide(28);
    assert(!locked.equals(pivoted));
    await shot("wiper-pivot");
    const pressed = await slide(45);
    assert(!pivoted.equals(pressed));
    await shot("wiper-tab");
    const slid = await slide(76);
    assert(!pressed.equals(slid));
    const removed = await slide(100);
    assert(!slid.equals(removed));
    await shot("wiper-removed");
    await page.locator("#next").click();
    await ready(wiperScenes[3].ids);
    await page.waitForSelector('.scene[data-stage-focus="j_hook"]');
    const start = await page.locator(".scene canvas").screenshot();
    const fixed = await slide(100);
    assert(!start.equals(fixed));
    await shot("wiper-locked");
    await page.reload();
    await ready(wiperScenes[3].ids);
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
  }
  if (!batteryOnly && !wiperOnly && !washerOnly) {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => {
      location.hash = "lamp";
    });
    const ready = async (ids) =>
      page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${ids.join(",")}"]`,
      );
    const shot = async (name) => {
      if (process.env.DOCS === "1")
        await page
          .locator(".viewer")
          .screenshot({ path: `docs/parts-stage-${name}.png` });
    };
    const slide = async (v) => {
      await page.locator("#stage-progress").fill(String(v));
      await page.waitForSelector(`.scene[data-stage-motion="${v / 100}"]`);
      return page.locator(".scene canvas").screenshot();
    };
    await ready(lampScenes[0].ids);
    await shot("headlamp-front");
    for (const key of lampScenes[0].ids) {
      await page.locator(`[data-part="${key}"]`).click();
      await ready([key]);
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
      if (key === lampBulb) await shot("headlamp-h4");
    }
    await page.locator("#next").click();
    await ready(lampScenes[1].ids);
    await page.waitForSelector('.scene[data-stage-focus="open_metal_seat"]');
    const closed = await page.locator(".scene canvas").screenshot();
    const unplugged = await slide(45);
    assert(!closed.equals(unplugged));
    await shot("headlamp-unplugged");
    const opened = await slide(100);
    assert(!unplugged.equals(opened));
    await shot("headlamp-boot-off");
    await page.locator("#next").click();
    await ready(lampScenes[2].ids);
    const seated = await page.locator(".scene canvas").screenshot();
    const unclipped = await slide(22);
    assert(!seated.equals(unclipped));
    await shot("headlamp-unclipped");
    const extracted = await slide(50);
    assert(!unclipped.equals(extracted));
    await shot("headlamp-extracted");
    const replaced = await slide(100);
    assert(!extracted.equals(replaced));
    await page.locator("#next").click();
    await ready(lampScenes[3].ids);
    const start = await page.locator(".scene canvas").screenshot();
    const covered = await slide(54);
    assert(!start.equals(covered));
    const finish = await slide(100);
    assert(!covered.equals(finish));
    await shot("headlamp-closed");
    await page.reload();
    await ready(lampScenes[3].ids);
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
  }
  if (!batteryOnly && !wiperOnly && !lampOnly) {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => {
      location.hash = "washer";
    });
    const ready = async (ids) =>
      page.waitForSelector(
        `.scene[data-stage-state="ready"][data-stage-parts="${ids.join(",")}"]`,
      );
    const shot = async (name) => {
      if (process.env.DOCS === "1")
        await page
          .locator(".viewer")
          .screenshot({ path: `docs/parts-stage-${name}.png` });
    };
    const slide = async (v) => {
      await page.locator("#stage-progress").fill(String(v));
      await page.waitForSelector(`.scene[data-stage-motion="${v / 100}"]`);
      return page.locator(".scene canvas").screenshot();
    };
    await ready(washerScenes[0].ids);
    await shot("washer-reservoir");
    const capClosed = await page.locator(".scene canvas").screenshot();
    const capOpen = await slide(100);
    assert(!capClosed.equals(capOpen));
    await shot("washer-cap-open");
    await page.locator("#next").click();
    await ready(washerScenes[1].ids);
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "16",
    );
    await shot("washer-system");
    for (const key of washerScenes[1].ids) {
      await page.locator(`[data-part="${key}"]`).click();
      await ready([key]);
      assert.equal(
        await page.locator(".scene").getAttribute("data-stage-instances"),
        "1",
      );
      if (key === "body.washer.pump_front") await shot("washer-pump");
    }
    await page.locator("#next").click();
    await ready(washerScenes[2].ids);
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "5",
    );
    const separated = await page.locator(".scene canvas").screenshot();
    await shot("washer-separate");
    const connected = await slide(42);
    assert(!separated.equals(connected));
    await shot("washer-connected");
    const brushing = await slide(72);
    assert(!connected.equals(brushing));
    await shot("washer-brush");
    const finished = await slide(100);
    assert(!brushing.equals(finished));
    await page.locator("#next").click();
    await ready(washerScenes[3].ids);
    assert.equal(
      await page.locator(".scene").getAttribute("data-stage-instances"),
      "4",
    );
    await shot("washer-spray");
    await page.reload();
    await ready(washerScenes[3].ids);
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    await page.locator("#next").click();
    assert.equal(
      await page.locator("#step h2").textContent(),
      "Работа завершена",
    );
  }
  assert.deepEqual(errors, []);
  console.log(
    `${washerOnly ? "Washer" : lampOnly ? "Headlamp" : wiperOnly ? "Wiper" : batteryOnly ? "Battery" : "Oil, air, battery, wiper, headlamp and washer"} scenes, phased actions, repeated hardware, individual GLBs, offline navigation and four viewports OK`,
  );
} finally {
  await browser.close();
}
