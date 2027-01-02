import "@fontsource-variable/manrope";
import "./style.css";
import {
  createElement,
  Wrench,
  BookOpen,
  Bookmark,
  Info,
  CarFront,
  ChevronsUpDown,
  Search,
  Clock,
  ArrowUpRight,
  ArrowLeft,
  ArrowRight,
  X,
  Check,
  Wind,
  CarBattery,
  Box,
  RotateCcw,
  Plus,
  Minus,
  ChevronDown,
} from "lucide";
import { guides } from "./guides";
import { getStepScene, serviceParts } from "./service-scenes.js";
import {
  parsePartsRoute,
  assemblyHref,
  DEFAULT_VEHICLE_ID,
} from "./vehicle-registry.js";
import { renderPartsPage } from "./part-catalog.js";
const $ = (q) => document.querySelector(q);
const icon = (i) =>
  createElement(i, { width: 21, height: 21, "stroke-width": 1.85 }).outerHTML;
const line = (d) =>
  `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="${d}"/></svg>`;
const parts = {
  oil: line(
    "M2 11h5l9 6 10-6h3L18 24H9L2 15zM12 14V9m-4 0h8M28 18q-4 6 0 6t0-6z",
  ),
  filter: icon(Wind),
  ignition: line(
    "M13 3h6v9l3 3-3 3v7h-6v-7l-3-3 3-3zM13 7h6M13 10h6M13 21h6M13 25v4m6-4v4",
  ),
  battery: icon(CarBattery),
  lamp: line("M17 6Q37 16 17 26Q12 16 17 6ZM3 11l9-2M2 17l9-2M3 23l9-2"),
  washer: line(
    "M2 16Q16 10 30 16L26 26Q16 22 6 26ZM16 9V5M10 10L7 7M22 10l3-3M16 24l6-6",
  ),
  wiper: line("M2 10Q16 3 30 10L26 24Q16 20 6 24ZM16 22l8-10M10 18l6-7"),
};
const main = $("main"),
  dialog = $("dialog");
const saved = new Set(JSON.parse(localStorage.favs || "[]"));
// Oil guide grew from six to eight steps: keep old inspection/completion
// progress on the corresponding new step, without changing other guides.
if (localStorage.getItem("oil-guide-revision") !== "2") {
  const previous = Number(localStorage.getItem("oil"));
  if (previous === 5 || previous === 6)
    localStorage.setItem("oil", String(previous + 2));
  localStorage.setItem("oil-guide-revision", "2");
}

let category = "Все",
  query = "",
  dispose,
  prevScroll = 0;
$(".logo").innerHTML = "<b>" + icon(Wrench) + "</b>АвтоГид";
$("#info").innerHTML = icon(Info);
function modal(html) {
  dialog.innerHTML =
    '<button aria-label="Закрыть">' + icon(X) + "</button>" + html;
  dialog.querySelector("button").onclick = () => dialog.close();
  dialog.showModal();
}
$("#info").onclick = () =>
  modal(
    "<h2>АвтоГид</h2><p>Выберите работу и следуйте шагам. Закладка сохраняет руководство на этом устройстве. Для установки откройте меню браузера и выберите «На экран Домой» или «Установить приложение».</p><p>Иллюстрации и 3D-схемы условные. Сверяйте детали и параметры по номеру кузова и заводскому руководству. При сомнениях обратитесь в сервис.</p>",
  );
function bookmark(id) {
  return `<button class="save" aria-label="В избранное" aria-pressed="${saved.has(id)}" data-id="${id}">${icon(Bookmark)}</button>`;
}
function meta(g) {
  return `<small>${icon(Clock)} ~${g[3]} мин <i></i><span class="bars level${g[4]}"><b></b><b></b><b></b></span>${g[4] == 1 ? "Легко" : "Средне"}</small>`;
}
document.addEventListener("click", (e) => {
  const b = e.target.closest(".save");
  if (!b) return;
  const id = b.dataset.id;
  if (saved.has(id)) saved.delete(id);
  else saved.add(id);
  localStorage.favs = JSON.stringify([...saved]);
  b.setAttribute("aria-pressed", saved.has(id));
  if (location.hash == "#saved") cards();
});
const fav = () => location.hash == "#saved";
function cards() {
  const list = guides.filter(
    (g) =>
      (!fav() || saved.has(g[0])) &&
      (category == "Все" || category == g[2]) &&
      g[1].toLowerCase().includes(query.toLowerCase().trim()),
  );
  $(".grid").innerHTML =
    list
      .map(
        (g) =>
          `<article><a href="#${g[0]}"><span class="part">${parts[g[0]]}</span><h3>${g[1]}</h3>${meta(g)}<em>${icon(ArrowUpRight)}</em></a>${bookmark(g[0])}</article>`,
      )
      .join("") ||
    "<p>" +
      (fav() && !saved.size
        ? "Нажмите значок закладки на карточке, чтобы добавить руководство."
        : "Ничего не найдено. Попробуйте другую категорию или запрос.") +
      "</p>";
}
function catalog() {
  main.innerHTML = `<section class="hero"><div class="copy"><strong>${icon(CarFront)} МОЙ АВТОМОБИЛЬ</strong><h1>Toyota Raum</h1><div class="spec">2000 г. <i></i> 5E <i></i> 1 496 см³</div><button id="choose">Выбрать авто ${icon(ChevronsUpDown)}</button></div><div class="car"><img src="/raum.webp" alt="Toyota Raum"></div><a class="motor-open" href="#engine">${icon(Box)} Двигатель 3D</a></section>
<div class="heading"><h2>${fav() ? "Избранное" : "Руководства"}</h2><label>${icon(Search)}<input type="search" placeholder="Поиск по работам" aria-label="Поиск по работам"></label></div><div class="tabs"></div><div class="grid"></div>`;
  $("#choose").onclick = () => {
    modal(
      '<h2>Выберите авто</h2><button class="vehicle"><img src="/raum.webp" alt=""><span>Toyota Raum<br>2000 г. · 5E · 1 496 см³</span>' +
        icon(Check) +
        "</button><p>Пока в каталоге одна модель.</p>",
    );
    $(".vehicle").onclick = () => {
      dialog.close();
      category = "Все";
      query = "";
      location.hash = "";
      catalog();
    };
  };
  $("input").value = query;
  $("input").oninput = (e) => {
    query = e.target.value;
    cards();
  };
  for (const name of ["Все", ...new Set(guides.map((g) => g[2]))]) {
    const b = document.createElement("button");
    b.textContent = name;
    b.className = category == name ? "active" : "";
    b.onclick = () => {
      $(".tabs .active").className = "";
      category = name;
      b.className = "active";
      cards();
    };
    $(".tabs").append(b);
  }
  cards();
}
let from = "";
async function repair(g) {
  const [id, title, , , , tools, steps] = g;
  main.innerHTML = `<a class="back" href="#${from}">${icon(ArrowLeft)} Toyota Raum · 2000 · 5E</a><div class="title"><h2>${title}</h2>${bookmark(id)}</div>${meta(g)}
<div class="repair"><section class="viewer"><div class="scene"></div><div class="controls">${["Приблизить", "Отдалить", "Сбросить вид"].map((n, i) => `<button aria-label="${n}">${icon([Plus, Minus, RotateCcw][i])}</button>`).join("")}</div><strong>${icon(Box)} 3D-СХЕМА</strong><div class="modes tabs"></div><footer>Вращайте пальцем · Выберите «Деталь» для крупного плана<br>Расположение деталей условное</footer></section>
<section class="instructions"><details open><summary>Что понадобится ${icon(ChevronDown)}</summary><p>${tools}.</p>Перед началом сверьте комплектацию и параметры с заводским руководством.</details><div id="step"></div><div id="step-visual" hidden></div></section></div>`;
  let n = Math.min(Number(localStorage[id]) || 0, steps.length);
  let stepViewer;
  function syncVisual() {
    const spec = getStepScene(id, n);
    const panel = $("#step-visual");
    if (!panel) return;
    panel.hidden = !spec;
    if (!spec) {
      if (getStepScene(id, 0)) stepViewer?.setStep(null);
      return;
    }
    panel.innerHTML =
      "<h3>3D: " +
      spec.title +
      "</h3><p>" +
      spec.info +
      "</p>" +
      '<button class="stage-open active" type="button">Показать этот шаг в 3D</button>' +
      (spec.assemblyId || ["filter", "ignition", "rear-wiper", "washer", "plate-light", "spare-access"].includes(id)
        ? '<a class="stage-assembly-link" href="' +
          assemblyHref(
            DEFAULT_VEHICLE_ID,
            spec.assemblyId || (id === "spare-access" ? (n === 6 ? "body_standard_tools" : "body_spare_deck_cover") : id === "plate-light" ? (n === 0 ? "body_back_trim" : n === 3 || n === 4 ? "body_license_lamps" : "body_back_garnish") : id === "filter" ? "air_cleaner_with_iat" : id === "rear-wiper" ? "body_back_wiper_arm" : id === "washer" ? (n >= 4 ? "body_washer_rear_line" : "body_washer_supply") : "ignition_on_head"),
          ) +
          '">' +
          (spec.assemblyId ? "Открыть разборную сборку деталей шага " : id === "filter"
            ? "Открыть полную разборную сборку впуска "
            : id === "spare-access" ? (n === 6 ? "Открыть комплект штатных инструментов " : "Открыть разборный отсек докатки ") : id === "plate-light" ? "Открыть разборную сборку этого узла " : id === "rear-wiper" ? "Открыть разборную сборку заднего дворника " : id === "washer" ? (n >= 4 ? "Открыть полную магистраль заднего омывателя " : "Открыть общий бачок и магистраль омывателя ") : "Открыть разборную систему зажигания ") +
          icon(Box) +
          "</a>"
        : "") +
      (id === "spare-access" || id === "spare-access-panels"
        ? '<a class="variant-link" href="#' +
          (id === "spare-access" ? 'spare-access-panels">У меня две панели: открыть тип 2' : 'spare-access">У меня круглая крышка: открыть тип 1') +
          "</a>"
        : "") +
      (spec.ids
        ? '<div class="stage-parts">' +
          ["all", ...spec.ids]
            .map(
              (key) =>
                '<button type="button" data-part="' +
                key +
                '" aria-pressed="' +
                (key === "all") +
                '">' +
                (key === "all" ? "Все детали" : serviceParts[key].title) +
                "</button>",
            )
            .join("") +
          "</div><small>Модели по каталогам и фотографиям; точные размеры и совместимость требуют сверки.</small>"
        : "") +
      (spec.motion
        ? '<div class="stage-motion"><label for="stage-progress">' +
          spec.motion.title +
          '</label><input id="stage-progress" type="range" min="0" max="100" value="0" aria-label="' +
          spec.motion.title +
          '"><div class="stage-motion-labels"><span>' +
          spec.motion.labelStart +
          "</span><span>" +
          spec.motion.labelEnd +
          '</span></div><button type="button" class="stage-play">Показать движение</button></div>'
        : "") +
      (spec.focus
        ? '<button class="stage-focus" type="button">' +
          spec.focus.title +
          "</button>"
        : "");
    const slider = panel.querySelector("#stage-progress");
    const motionPanel = panel.querySelector(".stage-motion");
    let motionFrame = 0;
    function resetMotion(chosen) {
      cancelAnimationFrame(motionFrame);
      if (!slider) return;
      slider.value = 0;
      motionPanel.hidden = chosen !== "all";
    }
    if (slider) {
      slider.oninput = () => {
        cancelAnimationFrame(motionFrame);
        stepViewer?.setMotion(Number(slider.value) / 100);
      };
      panel.querySelector(".stage-play").onclick = () => {
        cancelAnimationFrame(motionFrame);
        // Re-open this scene in case the user switched to a legacy vehicle view.
        stepViewer?.setStep(spec);
        slider.value = 0;
        const tick = (now) => {
          if (!slider.isConnected || motionPanel.hidden) return;
          if (!$(".scene")?.closest(".service-stage")) return;
          // Wait for GLBs to finish loading before starting the demonstration.
          if ($(".scene")?.dataset.stageState !== "ready") {
            if ($(".scene")?.dataset.stageState === "loading")
              motionFrame = requestAnimationFrame(tick);
            return;
          }
          start ??= now;
          const t = Math.min(1, (now - start) / 1800);
          slider.value = Math.round(100 * t);
          stepViewer?.setMotion(t);
          if (t < 1) motionFrame = requestAnimationFrame(tick);
        };
        let start;
        motionFrame = requestAnimationFrame(tick);
        if (innerWidth < 760)
          $(".viewer")?.scrollIntoView({ block: "center", behavior: "smooth" });
      };
    }
    panel.querySelector(".stage-open").onclick = () => {
      resetMotion("all");
      stepViewer?.setStep(spec);
      panel
        .querySelectorAll("[data-part]")
        .forEach((b) =>
          b.setAttribute("aria-pressed", b.dataset.part === "all"),
        );
      if (innerWidth < 760)
        $(".viewer")?.scrollIntoView({ block: "center", behavior: "smooth" });
    };
    panel.querySelectorAll("[data-part]").forEach(
      (btn) =>
        (btn.onclick = () => {
          resetMotion(btn.dataset.part);
          stepViewer?.setStep(spec, btn.dataset.part);
          panel
            .querySelectorAll("[data-part]")
            .forEach((b) => b.setAttribute("aria-pressed", b === btn));
          if (innerWidth < 760)
            $(".viewer")?.scrollIntoView({
              block: "center",
              behavior: "smooth",
            });
        }),
    );
    if (spec.focus)
      panel.querySelector(".stage-focus").onclick = () => {
        resetMotion(spec.focus.part);
        panel
          .querySelectorAll("[data-part]")
          .forEach((b) =>
            b.setAttribute("aria-pressed", b.dataset.part === spec.focus.part),
          );
        stepViewer?.setStep(
          {
            ...spec,
            motion: null,
            focusNode: spec.focus.node,
            direction: spec.focus.direction,
            fitScale: 1.35,
          },
          spec.focus.part,
        );
        if (innerWidth < 760)
          $(".viewer")?.scrollIntoView({ block: "center", behavior: "smooth" });
      };
    stepViewer?.setStep(spec);
  }
  function show() {
    localStorage[id] = n;
    const done = n === steps.length;
    $("#step").innerHTML =
      `<strong>${done ? "ГОТОВО" : "ШАГ " + (n + 1) + " ИЗ " + steps.length}</strong><progress max="${steps.length}" value="${Math.min(n + 1, steps.length)}"></progress><h2>${done ? "Работа завершена" : steps[n][0]}</h2><p>${done ? "Все шаги пройдены." : steps[n][1]}</p><div class="actions"><button id="prev" aria-label="Предыдущий шаг" ${!n ? "disabled" : ""}>${icon(ArrowLeft)}</button><button id="next" class="active">${done ? "Начать заново" : n === steps.length - 1 ? "Завершить" : "Следующий шаг"} ${icon(done ? RotateCcw : n === steps.length - 1 ? Check : ArrowRight)}</button></div>`;
    $("#prev").onclick = () => {
      n--;
      show();
    };
    $("#next").onclick = () => {
      n = done ? 0 : n + 1;
      show();
    };
    syncVisual();
  }
  show();
  const scene = $(".scene");
  try {
    const { viewer } = await import("./viewer");
    if (scene.isConnected) {
      dispose = stepViewer = viewer(scene, id);
      syncVisual();
    }
  } catch (err) {
    console.error(err);
    scene.textContent = "Для просмотра 3D включите WebGL.";
  }
}
async function motorPage() {
  main.innerHTML = `<section id="motor">
    <a href="#" class="motor-back">${icon(ArrowLeft)} К автомобилю</a>
    <div class="motor-title"><strong>Toyota Raum · 2000</strong><h1>5E-FE</h1><span>1 496 см³ · DOHC · 16 клапанов</span><a class="motor-assembly-link" href="${assemblyHref(DEFAULT_VEHICLE_ID, "engine_core")}">${icon(Box)} Разобрать двигатель</a><a class="motor-bay-link" href="${assemblyHref(DEFAULT_VEHICLE_ID, "engine_bay")}">${icon(Box)} Моторный отсек</a><a class="motor-system-link" href="${assemblyHref(DEFAULT_VEHICLE_ID, "vehicle_systems")}">${icon(Box)} Общая компоновка систем</a></div>
    <div class="motor-canvas"><span>Загрузка 5E-FE…</span></div>
    <div class="motor-zoom">${["Приблизить", "Отдалить", "Исходный вид"].map((n, i) => `<button aria-label="${n}">${icon([Plus, Minus, RotateCcw][i])}</button>`).join("")}</div>
    <div class="motor-views"></div>
    <div class="motor-note">Вращайте и приближайте модель · Размеры ориентировочные</div>
  </section>`;
  const host = $("#motor");
  try {
    const { showEngine } = await import("./motor-view");
    if (host.isConnected) dispose = showEngine(host);
  } catch (err) {
    console.error(err);
    host.querySelector(".motor-canvas span").textContent =
      "Для 3D нужен браузер с WebGL 2.";
  }
}
function render() {
  dispose?.();
  dispose = null;
  const motor = location.hash === "#engine";
  document.body.classList.toggle("motor-page", motor);
  if (motor) {
    motorPage();
    return;
  }
  const partRoute = parsePartsRoute(location.hash);
  const g = guides.find((x) => location.hash == "#" + x[0]);
  $("nav").innerHTML =
    `<a href="#" class="${!fav() && !partRoute ? "current" : ""}">${icon(BookOpen)} Руководства</a><a href="#parts" class="${partRoute ? "current" : ""}">${icon(Box)} Детали</a><a href="#saved" class="${fav() ? "current" : ""}">${icon(Bookmark)} Избранное</a>`;
  if (partRoute) {
    dispose = renderPartsPage(main, partRoute);
    return;
  }
  if (g) {
    prevScroll = scrollY;
    repair(g);
    scrollTo(0, 0);
  } else {
    if (from !== location.hash.slice(1)) {
      category = "Все";
      query = "";
      prevScroll = 0;
    }
    from = location.hash.slice(1);
    catalog();
    scrollTo(0, prevScroll);
  }
}
history.scrollRestoration = "manual";
window.onhashchange = render;
render();
