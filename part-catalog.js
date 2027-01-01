import {
  createElement,
  Search,
  ArrowLeft,
  ArrowUpRight,
  Box,
  Package,
  Droplets,
  Wind,
  CarBattery,
  Lightbulb,
  Wrench,
  Plus,
  Minus,
  RotateCcw,
  Download,
  Trash2,
  X,
  Check,
  Info,
} from "lucide";
import {
  getVehicle,
  getPart,
  vehicleRegistry,
  filterParts,
  partGroup,
  partGroups,
  isContext,
  catalogHref,
  partHref,
  assemblyHref,
  getAssembly,
  assemblyInstances,
  assemblyPresentation,
} from "./vehicle-registry.js";
import { modelUrl } from "./model-assets.js";
import { guides } from "./guides.js";
import { getStepScene } from "./service-scenes.js";
import {
  packStatus,
  downloadPack,
  clearOptionalPack,
} from "./offline-parts.js";

const icon = (i) =>
  createElement(i, { width: 20, height: 20, "stroke-width": 1.85 }).outerHTML;
const groupIcon = {
  oil: Droplets,
  air: Wind,
  battery: CarBattery,
  wiper: Wind,
  headlamp: Lightbulb,
  washer: Droplets,
  other: Wrench,
};
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const stateByVehicle = new Map();
const getState = (id) => {
  if (!stateByVehicle.has(id))
    stateByVehicle.set(id, {
      query: "",
      group: "all",
      showContexts: false,
      scroll: 0,
    });
  return stateByVehicle.get(id);
};
function safeSource(value) {
  try {
    const u = new URL(value);
    return u.protocol === "https:" || u.protocol === "http:" ? u : null;
  } catch {
    return null;
  }
}
function guideLinks(partId) {
  return guides
    .map((g) => ({
      id: g[0],
      title: g[1],
      steps: g[6]
        .map((step, i) =>
          getStepScene(g[0], i)?.ids?.includes(partId) ? i + 1 : null,
        )
        .filter(Boolean),
    }))
    .filter((x) => x.steps.length);
}
// Reuse reviewed view orientation hints where they exist, without building
// the original car. Part detail starts at a useful, independent orientation.
function viewOptions(part) {
  for (const g of guides)
    for (let i = 0; i < g[6].length; i++) {
      const scene = getStepScene(g[0], i);
      if (scene?.partDirections?.[part.id] || scene?.partRotations?.[part.id]) {
        return {
          direction: scene.partDirections?.[part.id],
          rotation: scene.partRotations?.[part.id],
        };
      }
    }
  const direction = part.viewDirection;
  return Array.isArray(direction) &&
    direction.length === 3 &&
    direction.every(Number.isFinite) &&
    direction.some((v) => v !== 0)
    ? { direction }
    : {};
}
function sourceMarkup(part) {
  const sources = (part.sources || []).map(safeSource).filter(Boolean);
  return sources
    .map(
      (url, i) =>
        '<a class="part-source" target="_blank" rel="noopener noreferrer" href="' +
        esc(url.href) +
        '"><span>' +
        esc(url.hostname) +
        "</span><small>Источник " +
        (i + 1) +
        "</small>" +
        icon(ArrowUpRight) +
        "</a>",
    )
    .join("");
}
function dimensions(part) {
  if (!part.dimensionsMm || !Object.keys(part.dimensionsMm).length)
    return "<p>Точные размеры не подтверждены. Модель учебная.</p>";
  const labels = {
    diameter: "Диаметр",
    height: "Высота",
    length: "Длина",
    width: "Ширина",
    thickness: "Толщина",
    gasketInnerDiameter: "Внутренний диаметр уплотнения",
    gasketOuterDiameter: "Наружный диаметр уплотнения",
    outerDiameter: "Наружный диаметр",
    innerDiameter: "Внутренний диаметр",
    pcd: "Диаметр окружности крепления",
    threadDiameter: "Диаметр резьбы",
    threadReach: "Длина резьбовой части",
    wrench: "Размер под ключ",
    electrodeGap: "Номинальный электродный зазор",
    threadPitch: "Шаг резьбы",
  };
  return (
    '<p class="part-hint">Указаны только размеры из реестра; не допуски для изготовления.</p><dl class="part-dims">' +
    Object.entries(part.dimensionsMm)
      .filter(([, v]) => v != null)
      .map(
        ([k, v]) =>
          "<div><dt>" +
          esc(labels[k] || k) +
          "</dt><dd>" +
          esc(Array.isArray(v) ? v.join(" × ") : v) +
          " мм</dd></div>",
      )
      .join("") +
    "</dl>"
  );
}

function renderError(main, message) {
  main.innerHTML =
    '<section class="parts-empty"><h1>' +
    esc(message) +
    '</h1><p>Проверьте адрес или выберите модель из каталога.</p><a class="parts-primary" href="#parts">' +
    icon(ArrowLeft) +
    " Каталог деталей</a></section>";
  return () => {};
}
export function renderPartsPage(main, route) {
  if (route.type === "invalid")
    return renderError(main, "Некорректный адрес каталога");
  const vehicle = getVehicle(route.vehicleId);
  if (!vehicle) return renderError(main, "Автомобиль не найден");
  if (route.type === "assembly") {
    const assembly = getAssembly(vehicle.id, route.assemblyId);
    if (!assembly) return renderError(main, "Сборка не найдена");
    return assemblyPage(main, vehicle, assembly);
  }
  if (route.type === "detail") {
    const part = getPart(vehicle.id, route.partId);
    if (!part) return renderError(main, "Деталь не найдена");
    return detailPage(main, vehicle, part);
  }
  return listPage(main, vehicle);
}

function listPage(main, vehicle) {
  const state = getState(vehicle.id);
  const actual = vehicle.parts.filter((p) => !isContext(p)).length,
    contexts = vehicle.parts.length - actual;
  main.innerHTML = `<section class="parts-hero"><div><span class="parts-kicker">${icon(Box)} БИБЛИОТЕКА 3D-МОДЕЛЕЙ</span><h1>Каталог деталей</h1><p>${esc(vehicle.title)} · ${esc(vehicle.shortSpec)}</p><div class="parts-counts"><b>${actual}</b> деталей <span></span><b>${contexts}</b> учебных контекстов</div></div><div class="parts-hero-art" aria-hidden="true">${icon(Package)}</div></section>
 ${(vehicle.assemblies || []).map((a) => `<a class="assembly-feature" href="${assemblyHref(vehicle.id, a.id)}"><span class="assembly-feature-icon">${icon(Package)}</span><span><small>РАЗБОРНАЯ 3D-СБОРКА</small><b>${esc(a.title)}</b><small>${esc(a.subtitle)} · ${assemblyInstances(a).length} элементов</small></span>${icon(ArrowUpRight)}</a>`).join("")}
 <section class="parts-catalog-tools" aria-label="Поиск и фильтры">
  ${
    Object.values(vehicleRegistry).length > 1
      ? '<label class="parts-vehicle-select">Автомобиль <select id="parts-vehicle">' +
        Object.values(vehicleRegistry)
          .map(
            (v) =>
              '<option value="' +
              esc(v.id) +
              '" ' +
              (v.id === vehicle.id ? "selected" : "") +
              ">" +
              esc(v.title + " · " + v.shortSpec) +
              "</option>",
          )
          .join("") +
        "</select></label>"
      : ""
  }
  <div class="parts-searchbox"><label for="parts-search">${icon(Search)}<input id="parts-search" type="search" placeholder="Название, артикул или код детали" aria-label="Поиск деталей"></label><button id="parts-search-clear" type="button" aria-label="Очистить поиск">${icon(X)}</button></div>
  <div class="parts-filters" id="parts-filters"></div>
  <div class="parts-results-row"><p id="parts-result" role="status" aria-live="polite"></p><label class="parts-toggle"><input id="parts-contexts" type="checkbox"> Учебные контексты</label></div>
  <details class="parts-pack" id="parts-pack"><summary><div class="parts-pack-copy"><strong>${icon(Download)} Офлайн-набор автомобиля</strong><small id="pack-status" role="status" aria-live="polite">Проверка наличия моделей…</small></div><span class="parts-pack-expand">Управление ${icon(ArrowUpRight)}</span></summary><div class="parts-pack-body"><div class="parts-pack-actions"><button id="pack-download" type="button" disabled>${icon(Download)} Загрузить</button><button id="pack-clear" type="button" disabled>${icon(Trash2)} Удалить дополнительные</button><button id="pack-cancel" type="button" hidden>Отменить</button></div><p class="parts-pack-note">Модели текущих инструкций сохраняются при установке приложения. Дополнительные детали можно скачать отдельно; очистка их кэша не удаляет инструкции.</p></div></details>
 </section>
 <section id="part-list" class="parts-list" aria-label="Детали автомобиля"></section>`;
  const root = main.querySelector(".parts-catalog-tools"),
    search = main.querySelector("#parts-search"),
    filters = main.querySelector("#parts-filters"),
    contextsInput = main.querySelector("#parts-contexts"),
    list = main.querySelector("#part-list"),
    result = main.querySelector("#parts-result");
  const packText = root.querySelector("#pack-status"),
    download = root.querySelector("#pack-download"),
    clear = root.querySelector("#pack-clear"),
    cancel = root.querySelector("#pack-cancel");
  let disposed = false,
    activeDownload = null,
    refreshing = 0;
  function draw() {
    const found = filterParts(vehicle, state);
    result.textContent = `Показано ${found.length} из ${state.showContexts ? vehicle.parts.length : actual}`;
    filters
      .querySelectorAll("button")
      .forEach((b) =>
        b.setAttribute("aria-pressed", String(b.dataset.group === state.group)),
      );
    root.querySelector("#parts-search-clear").hidden = !state.query;
    list.innerHTML = found.length
      ? found
          .map((p) => {
            const group = partGroup(p),
              oem = p.oemReference || "Артикул не подтверждён";
            return `<a class="part-card" data-part-id="${esc(p.id)}" href="${partHref(vehicle.id, p.id)}"><span class="part-card-icon">${icon(groupIcon[group.id] || Box)}</span><div class="part-card-body"><small>${esc(isContext(p) ? "Учебный контекст" : group.title)}</small><h3>${esc(p.nameRu)}</h3><span class="part-card-ref">${esc(oem)}</span></div><span class="part-card-arrow">${icon(ArrowUpRight)}</span></a>`;
          })
          .join("")
      : `<div class="parts-empty"><span>${icon(Search)}</span><h2>Детали не найдены</h2><p>Попробуйте другой артикул или название, либо сбросьте фильтры.</p><button id="parts-reset" class="parts-primary">Сбросить фильтры</button></div>`;
    list.querySelectorAll("a").forEach((a) =>
      a.addEventListener("click", () => {
        state.scroll = scrollY;
      }),
    );
    const reset = list.querySelector("#parts-reset");
    if (reset)
      reset.onclick = () => {
        state.query = "";
        state.group = "all";
        state.showContexts = false;
        search.value = "";
        contextsInput.checked = false;
        draw();
      };
  }
  function initFilters() {
    const present = partGroups.filter((g) =>
      vehicle.parts.some((p) => partGroup(p).id === g.id),
    );
    for (const g of [{ id: "all", title: "Все узлы" }, ...present]) {
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.group = g.id;
      b.textContent = g.title;
      b.setAttribute("aria-pressed", "false");
      b.onclick = () => {
        state.group = g.id;
        draw();
      };
      filters.append(b);
    }
  }
  const vehicleSelect = root.querySelector("#parts-vehicle");
  if (vehicleSelect)
    vehicleSelect.onchange = () => {
      state.scroll = scrollY;
      location.hash = catalogHref(vehicleSelect.value);
    };
  search.value = state.query;
  contextsInput.checked = state.showContexts;
  initFilters();
  draw();
  search.oninput = () => {
    state.query = search.value;
    draw();
  };
  root.querySelector("#parts-search-clear").onclick = () => {
    search.value = "";
    state.query = "";
    draw();
    search.focus();
  };
  contextsInput.onchange = () => {
    state.showContexts = contextsInput.checked;
    draw();
  };
  async function refreshPack() {
    const token = ++refreshing;
    try {
      const status = await packStatus(vehicle);
      if (disposed || token !== refreshing || activeDownload) return;
      if (!status.controlled) {
        packText.textContent = status.supported
          ? "Дождитесь установки офлайн-режима и обновите страницу."
          : "Этот браузер не поддерживает офлайн-наборы.";
        download.disabled = clear.disabled = true;
        return;
      }
      packText.textContent =
        status.ready === status.total
          ? `Доступно офлайн: ${status.total} из ${status.total}`
          : `${status.ready} из ${status.total} моделей сохранено`;
      download.disabled = status.ready === status.total;
      clear.disabled = status.optional === 0;
    } catch (err) {
      if (!disposed && token === refreshing) {
        packText.textContent = "Не удалось проверить офлайн-хранилище.";
        download.disabled = clear.disabled = true;
      }
    }
  }
  download.onclick = async () => {
    if (activeDownload) return;
    activeDownload = new AbortController();
    download.disabled = clear.disabled = true;
    cancel.hidden = false;
    let failure = "";
    try {
      await downloadPack(vehicle, {
        signal: activeDownload.signal,
        onProgress: (done, total) => {
          if (!disposed)
            packText.textContent = `Сохранено ${done} из ${total}…`;
        },
      });
    } catch (err) {
      failure =
        err.name === "AbortError"
          ? "Загрузка остановлена. Уже сохранённые модели остаются."
          : err.message;
    } finally {
      activeDownload = null;
      cancel.hidden = true;
      if (!disposed) {
        await refreshPack();
        if (failure)
          packText.textContent = failure + " " + packText.textContent;
      }
    }
  };
  cancel.onclick = () => activeDownload?.abort();
  clear.onclick = async () => {
    download.disabled = clear.disabled = true;
    try {
      await clearOptionalPack(vehicle);
      await refreshPack();
    } catch {
      packText.textContent = "Не удалось очистить дополнительные модели.";
      await refreshPack();
    }
  };
  navigator.serviceWorker?.addEventListener("controllerchange", refreshPack);
  refreshPack();
  requestAnimationFrame(() => {
    if (!disposed) scrollTo(0, state.scroll);
  });
  return () => {
    disposed = true;
    activeDownload?.abort();
    navigator.serviceWorker?.removeEventListener(
      "controllerchange",
      refreshPack,
    );
  };
}

function detailPage(main, vehicle, part) {
  const group = partGroup(part),
    related = guideLinks(part.id),
    assemblies = (vehicle.assemblies || []).filter((a) =>
      assemblyInstances(a).some((i) => i.partId === part.id),
    );
  main.innerHTML = `<a class="back part-back" href="${catalogHref(vehicle.id)}">${icon(ArrowLeft)} Каталог деталей</a>
 <div class="part-detail-heading"><span class="parts-kicker">${esc(vehicle.title)} · ${esc(vehicle.shortSpec)} · ${esc(group.title)}</span><h1>${esc(part.nameRu)}</h1><p>${esc(part.nameEn)}</p></div>
 <section class="part-detail-layout">
 <div class="part-model-panel">
  <div class="part-model-frame"><div class="part-model-canvas" data-part-id="${esc(part.id)}" data-part-state="loading"></div><strong class="part-view-badge">${icon(Box)} 3D-МОДЕЛЬ</strong><div class="part-view-controls">${["Приблизить", "Отдалить", "Исходный вид"].map((n, i) => '<button type="button" aria-label="' + n + '" disabled>' + icon([Plus, Minus, RotateCcw][i]) + "</button>").join("")}</div><span class="part-view-status" role="status">Загрузка 3D-модели…</span><div class="part-view-note">Вращайте пальцем или мышью · приближайте</div></div>
  <div class="part-model-caption"><span>${icon(Info)} ${isContext(part) ? "Учебный контекст, не деталь автомобиля" : "Оригинальная учебная модель"}</span><button id="part-retry" type="button">${icon(RotateCcw)} Загрузить заново</button></div>
 </div>
 <div class="part-detail-info">
 <section class="part-detail-card"><span class="parts-kicker">НОМЕР И ВАРИАНТ</span><h2>${esc(part.oemReference || "Артикул не подтверждён")}</h2><p>${esc(part.variant || "")}</p><code>${esc(part.id)}</code></section>
 <section class="part-detail-card"><h2>Размеры и ограничения</h2>${dimensions(part)}${part.thread ? "<p>Резьба (реестр): " + esc(part.thread) + "</p>" : ""}<div class="part-caution">${icon(Info)}<div><b>Не заводская CAD-модель</b><p>Сверяйте артикул и комплектацию по номеру кузова. Не используйте модель для определения момента затяжки, допусков или изготовления.</p><small>${esc(part.geometryCertainty || "Геометрия ориентировочная.")}</small></div></div></section>
 ${assemblies.length ? `<section class="part-detail-card"><h2>Сборки</h2>${assemblies.map((a) => `<a class="part-related" href="${assemblyHref(vehicle.id, a.id)}"><span><b>${esc(a.title)}</b><small>Открыть разборную сборку</small></span>${icon(ArrowUpRight)}</a>`).join("")}</section>` : ""}
 <section class="part-detail-card"><h2>Инструкции</h2>${related.length ? related.map((g) => `<a class="part-related" href="#${esc(g.id)}"><span><b>${esc(g.title)}</b><small>Сцены: ${g.steps.join(", ")}</small></span>${icon(ArrowUpRight)}</a>`).join("") : "<p>Эта модель пока не используется в инструкциях.</p>"}</section>
 <section class="part-detail-card"><h2>Источники модели</h2>${sourceMarkup(part) || "<p>Дополнительный источник не указан.</p>"}</section>
 </div></section>`;
  let disposed = false,
    disposeViewer,
    launchToken = 0;
  async function launch() {
    const ticket = ++launchToken;
    disposeViewer?.();
    disposeViewer = null;
    const host = main.querySelector(".part-model-canvas");
    host.dataset.partState = "loading";
    const status = main.querySelector(".part-view-status");
    status.hidden = false;
    status.textContent = "Загрузка 3D-модели…";
    try {
      const { partViewer } = await import("./part-viewer.js");
      if (disposed || ticket !== launchToken || !host.isConnected) return;
      disposeViewer = partViewer(host, modelUrl(vehicle.id, part.id), {
        ...viewOptions(part),
        label: part.nameRu,
      });
    } catch (err) {
      if (!disposed && ticket === launchToken) {
        host.dataset.partState = "error";
        status.textContent = "Не удалось открыть 3D-просмотр.";
      }
      console.error(err);
    }
  }
  for (const b of main.querySelectorAll('button[data-vehicle-view]')) b.onclick = () => {
    disposeViewer?.setVehicleView?.(b.dataset.vehicleView);
    for (const k of main.querySelectorAll('button[data-vehicle-view]')) k.setAttribute('aria-pressed', String(k === b));
  };
  main.querySelector("#part-retry").onclick = launch;
  launch();
  scrollTo(0, 0);
  return () => {
    disposed = true;
    ++launchToken;
    disposeViewer?.();
  };
}

function assemblyPage(main, vehicle, assembly) {
  const instances = assemblyInstances(assembly);
  const unique = new Set(instances.map((i) => i.partId));
  const progressive = Array.isArray(assembly.initialVisible);
  const presentation = assemblyPresentation(assembly);
  const hierarchical = progressive && Array.isArray(assembly.sections);
  const groupsById = new Map(assembly.groups.map((g) => [g.id, g]));
  const instancesById = new Map(instances.map((i) => [i.id, i]));
  const sectionInstances = (section) =>
    section.groupIds.flatMap((id) => groupsById.get(id).instances)
      .concat((section.sharedInstanceIds || []).map((id) => instancesById.get(id)));
  // A belt and another subsystem can use the same physical pulley. Reuse
  // its canonical ID for section visibility, never instantiate another mesh.
  const renderShared = (section) => {
    const shared = (section.sharedInstanceIds || []).map((id) => instancesById.get(id));
    if (!shared.length) return "";
    return `<div class="assembly-shared-parts"><small>Общие детали (без дубликатов):</small>${shared.map((i) => {
      const p = getPart(vehicle.id, i.partId);
      const label = i.nameRu || p.nameRu;
      return `<div class="assembly-shared-row"><a class="assembly-section-link" href="${partHref(vehicle.id,p.id)}">${esc(label)} ${icon(ArrowUpRight)}</a><button type="button" data-isolate="${esc(i.id)}" aria-label="Изолировать ${esc(label)}" disabled>Только</button></div>`;
    }).join("")}</div>`;
  };
  const renderGroup = (g, open = false) =>
    `<details class="assembly-group" ${open ? "open" : ""}><summary><input type="checkbox" data-group-check="${esc(g.id)}" aria-label="Показать детали узла ${esc(g.title)}" checked disabled><span class="assembly-group-title">${esc(g.title)}</span><span class="assembly-group-actions"><small>${g.instances.length}</small><button type="button" data-isolate-group="${esc(g.id)}" aria-label="Изолировать узел ${esc(g.title)}" aria-pressed="false" disabled>Только узел</button></span></summary><div class="assembly-group-items">${g.instances
      .map((inst) => {
        const p = getPart(vehicle.id, inst.partId);
        return `<div class="assembly-instance"><label><input type="checkbox" data-instance-check="${esc(inst.id)}" checked disabled><span>${esc(inst.nameRu || p.nameRu)}<small>${esc(p.oemReference || inst.sourceInstanceId || inst.id)} · ${esc(inst.sourceInstanceId || inst.id)}</small></span></label><button data-isolate="${esc(inst.id)}" type="button" aria-label="Изолировать ${esc(p.nameRu)}" disabled>Только</button><a href="${partHref(vehicle.id, p.id)}" aria-label="Модель ${esc(p.nameRu)}">${icon(ArrowUpRight)}</a></div>`;
      })
      .join("")}</div></details>`;
  const contents = assembly.sections
    ? assembly.sections
        .map(
          (section) =>
            `<details class="assembly-section"><summary><input type="checkbox" data-section-check="${esc(section.id)}" aria-label="Показать детали системы ${esc(section.title)}" disabled><span class="assembly-section-title">${esc(section.title)}</span><span class="assembly-group-actions"><small>${sectionInstances(section).length}</small><button type="button" data-isolate-section="${esc(section.id)}" aria-label="Изолировать систему ${esc(section.title)}" aria-pressed="false" disabled>Только узел</button></span></summary><div class="assembly-section-items"><a class="assembly-section-link" href="${assemblyHref(vehicle.id, section.sourceAssembly)}">Открыть отдельную сборку ${icon(ArrowUpRight)}</a>${section.groupIds.map((id) => renderGroup(groupsById.get(id))).join("")}${renderShared(section)}</div></details>`,
        )
        .join("")
    : assembly.groups
        .map((g, index) =>
          renderGroup(
            g,
            !progressive && (instances.length <= 200 || index === 0),
          ),
        )
        .join("");
  main.innerHTML = `<a class="back part-back" href="${catalogHref(vehicle.id)}">${icon(ArrowLeft)} Каталог деталей</a>
  <div class="part-detail-heading"><span class="parts-kicker">${esc(vehicle.title)} · ${esc(vehicle.shortSpec)} · РАЗБОРНАЯ СБОРКА</span><h1>${esc(assembly.title)}</h1><p>${esc(assembly.subtitle)} · ${unique.size} моделей · ${instances.length} экземпляров</p></div>
  <section class="part-detail-layout assembly-layout">
    <div class="part-model-panel"><div class="part-model-frame"><div class="part-model-canvas" data-part-state="loading" data-assembly-id="${esc(assembly.id)}"></div><strong class="part-view-badge">${icon(Package)} СБОРКА</strong><div class="part-view-controls">${["Приблизить", "Отдалить", "Исходный вид"].map((name, i) => `<button aria-label="${name}" disabled type="button">${icon([Plus, Minus, RotateCcw][i])}</button>`).join("")}</div><span class="part-view-status" role="status">Загрузка деталей…</span><div class="part-view-note">Вращайте, приближайте, выбирайте детали</div></div>
      ${presentation.mirrorX ? `<div class="vehicle-orientation" aria-label="Ориентация автомобиля"><b>Праворульная Toyota Raum</b><span>Правая и левая стороны — как по ходу автомобиля.</span><div><button type="button" data-vehicle-view="rear" disabled>Сзади (как у водителя)</button><button type="button" data-vehicle-view="front" disabled>Спереди</button><button type="button" data-vehicle-view="top" disabled>Сверху</button></div></div>` : ""}
      <div class="assembly-explode"><label for="assembly-explode">${progressive ? "Разобрать видимые детали" : "Разобрать сборку"}</label>${hierarchical ? `<div class="assembly-mode-row" aria-label="Режим разборки"><button type="button" data-explode-mode="sections" aria-pressed="true" disabled>По узлам</button><button type="button" data-explode-mode="parts" aria-pressed="false" disabled>По деталям</button></div>` : ""}<input id="assembly-explode" type="range" min="0" max="100" value="0" disabled aria-label="Разобрать сборку"><div><span>Собрана</span><b id="assembly-percent">0%</b><span>Разобрана</span></div><div class="assembly-action-row"><button type="button" id="assembly-assemble" disabled>Собрать</button><button type="button" id="assembly-disassemble" disabled>Разобрать</button></div></div>
      <div class="part-model-caption"><span>${icon(Info)} Учебная сборка, не заводская CAD</span><button id="part-retry" type="button">${icon(RotateCcw)} Загрузить заново</button></div>
    </div>
    <div class="part-detail-info">
      <section class="part-detail-card assembly-tree"><h2>Состав сборки</h2><p id="assembly-count" role="status">${progressive ? "Загрузка обзора…" : instances.length + " из " + instances.length + " видимы"}</p>
      ${progressive ? `<p class="assembly-load-note" id="assembly-load-count">Геометрия загружается по выбору. Откройте узел, чтобы видеть его детали, или загрузите все.</p><div class="assembly-selection-actions"><button type="button" id="assembly-overview" disabled>Только обзор</button><button type="button" id="assembly-show-all" disabled>Показать все детали</button>${assembly.id === "vehicle_systems" ? `<button type="button" id="assembly-mechanical" disabled>Без кузова</button>` : ""}</div>` : `<button type="button" id="assembly-show-all" disabled>Показать всё</button>`}
      ${contents}
      </section>
      <section class="part-detail-card"><h2>О модели</h2><div class="part-caution">${icon(Info)}<div><b>Локальная учебная компоновка</b><p>${esc(assembly.description)}</p></div></div></section>
      <section class="part-detail-card"><h2>Источники</h2>${sourceMarkup(assembly)}</section>
    </div>
  </section>`;
  const allIds = instances.map((i) => i.id);
  const selected = new Set(progressive ? assembly.initialVisible : allIds);
  let explodeMode = hierarchical ? "sections" : "parts";
  const controls = main.querySelectorAll(
    "#assembly-explode, #assembly-assemble, #assembly-disassemble, #assembly-show-all, #assembly-overview, #assembly-mechanical, [data-explode-mode], [data-group-check], [data-section-check], [data-instance-check], [data-isolate], [data-isolate-group], [data-isolate-section]",
  );
  const slider = main.querySelector("#assembly-explode");
  const host = main.querySelector(".part-model-canvas");
  let disposeViewer,
    disposed = false,
    token = 0,
    ready = false;
  function update(render = true) {
    if (!progressive)
      main.querySelector("#assembly-count").textContent =
        selected.size + " из " + allIds.length + " видимы";
    for (const c of main.querySelectorAll("[data-instance-check]"))
      c.checked = selected.has(c.dataset.instanceCheck);
    for (const c of main.querySelectorAll("[data-group-check]")) {
      const g = assembly.groups.find((g) => g.id === c.dataset.groupCheck);
      const n = g.instances.filter((i) => selected.has(i.id)).length;
      c.checked = n === g.instances.length;
      c.indeterminate = n > 0 && n < g.instances.length;
    }
    for (const b of main.querySelectorAll("[data-isolate-group]")) {
      const group = assembly.groups.find(
        (g) => g.id === b.dataset.isolateGroup,
      );
      b.setAttribute(
        "aria-pressed",
        String(
          selected.size === group.instances.length &&
            group.instances.every((i) => selected.has(i.id)),
        ),
      );
    }
    for (const c of main.querySelectorAll("[data-section-check]")) {
      const section = assembly.sections.find(
        (s) => s.id === c.dataset.sectionCheck,
      );
      const items = sectionInstances(section);
      const count = items.filter((i) => selected.has(i.id)).length;
      c.checked = count === items.length;
      c.indeterminate = count > 0 && count < items.length;
    }
    for (const b of main.querySelectorAll("[data-isolate-section]")) {
      const section = assembly.sections.find(
        (s) => s.id === b.dataset.isolateSection,
      );
      const items = sectionInstances(section);
      b.setAttribute(
        "aria-pressed",
        String(
          selected.size === items.length &&
            items.every((i) => selected.has(i.id)),
        ),
      );
    }
    if (ready && render) disposeViewer?.setVisible(selected);
  }
  function progress(p) {
    main.querySelector("#assembly-count").textContent =
      p.visible + " из " + allIds.length + " видимы";
    const note = main.querySelector("#assembly-load-count");
    if (note)
      note.textContent =
        p.state === "loading"
          ? "Загрузка: " +
            p.visible +
            " из " +
            p.selected +
            " выбранных деталей…"
          : p.state === "partial"
            ? "Выбрано " +
              p.selected +
              ", недоступно " +
              p.failed +
              ". Выберите сохранённый узел или повторите после подключения."
            : p.loaded === p.total
              ? "Все экземпляры загружены. Переключение без повторной загрузки."
              : "Подготовлено " +
                p.loaded +
                " из " +
                p.total +
                " экземпляров. Остальные загружаются по выбору.";
  }
  function changeExplode(value) {
    slider.value = String(value);
    main.querySelector("#assembly-percent").textContent = slider.value + "%";
    if (ready)
      disposeViewer?.setExplode(Number(slider.value) / 100, explodeMode);
  }
  function chooseMode(mode) {
    explodeMode = mode === "parts" ? "parts" : "sections";
    for (const b of main.querySelectorAll("[data-explode-mode]"))
      b.setAttribute(
        "aria-pressed",
        String(b.dataset.explodeMode === explodeMode),
      );
    changeExplode(slider.value);
  }
  for (const b of main.querySelectorAll("[data-explode-mode]"))
    b.onclick = () => chooseMode(b.dataset.explodeMode);
  const overview = main.querySelector("#assembly-overview");
  if (overview)
    overview.onclick = () => {
      selected.clear();
      assembly.initialVisible.forEach((id) => selected.add(id));
      slider.value = "0";
      chooseMode(hierarchical ? "sections" : "parts");
      update();
    };
  const mechanical = main.querySelector("#assembly-mechanical");
  if (mechanical)
    mechanical.onclick = () => {
      // Restore the original mechanical-only overview without discarding
      // any vehicle data or affecting physical/canonical instance IDs.
      selected.clear();
      for (const id of assembly.initialVisible) {
        const part = instancesById.get(id);
        if (part && !part.partId.startsWith("body.structure.") && !part.partId.startsWith("body.washer.") && !part.partId.startsWith("electric.headlamp.")) selected.add(id);
      }
      slider.value = "0";
      chooseMode(hierarchical ? "sections" : "parts");
      update();
    };
  slider.oninput = () => changeExplode(slider.value);
  main.querySelector("#assembly-assemble").onclick = () => changeExplode(0);
  main.querySelector("#assembly-disassemble").onclick = () =>
    changeExplode(100);
  main.querySelector("#assembly-show-all").onclick = () => {
    allIds.forEach((id) => selected.add(id));
    update();
  };
  for (const c of main.querySelectorAll("[data-instance-check]"))
    c.onchange = () => {
      c.checked
        ? selected.add(c.dataset.instanceCheck)
        : selected.delete(c.dataset.instanceCheck);
      update();
    };
  for (const c of main.querySelectorAll("[data-group-check]"))
    c.onchange = () => {
      const g = assembly.groups.find((g) => g.id === c.dataset.groupCheck);
      g.instances.forEach((i) =>
        c.checked ? selected.add(i.id) : selected.delete(i.id),
      );
      update();
    };
  for (const b of main.querySelectorAll("[data-isolate]"))
    b.onclick = () => {
      selected.clear();
      selected.add(b.dataset.isolate);
      update();
    };
  for (const b of main.querySelectorAll("[data-isolate-group]"))
    b.onclick = (event) => {
      event.preventDefault();
      event.stopPropagation();
      const group = assembly.groups.find(
        (g) => g.id === b.dataset.isolateGroup,
      );
      selected.clear();
      group.instances.forEach((i) => selected.add(i.id));
      b.closest("details").open = true;
      update();
    };
  for (const c of main.querySelectorAll("[data-section-check]"))
    c.onchange = () => {
      const section = assembly.sections.find(
        (s) => s.id === c.dataset.sectionCheck,
      );
      sectionInstances(section).forEach((i) =>
        c.checked ? selected.add(i.id) : selected.delete(i.id),
      );
      update();
    };
  for (const b of main.querySelectorAll("[data-isolate-section]"))
    b.onclick = (event) => {
      event.preventDefault();
      event.stopPropagation();
      const section = assembly.sections.find(
        (s) => s.id === b.dataset.isolateSection,
      );
      selected.clear();
      sectionInstances(section).forEach((i) => selected.add(i.id));
      b.closest("details").open = true;
      update();
    };
  async function launch() {
    const ticket = ++token;
    disposeViewer?.();
    ready = false;
    for (const c of controls) c.disabled = true;
    host.dataset.partState = "loading";
    main.querySelector(".part-view-status").hidden = false;
    try {
      const { partViewer } = await import("./part-viewer.js");
      if (disposed || ticket !== token || !host.isConnected) return;
      disposeViewer = partViewer(host, null, {
        label: assembly.title,
        direction: presentation.direction,
        mirrorX: presentation.mirrorX,
        vehicleViews: presentation.views,
        ...(progressive
          ? {
              initialVisible: [...selected],
              explodeMode,
              onProgress: (p) => {
                if (!disposed && ticket === token) progress(p);
              },
            }
          : {}),
        instances: instances.map((i) => ({
          ...i,
          url: modelUrl(vehicle.id, i.partId),
        })),
        onReady: () => {
          if (disposed || ticket !== token) return;
          ready = true;
          for (const c of controls) c.disabled = false;
          for (const b of main.querySelectorAll('button[data-vehicle-view]')) b.disabled = false;
          update(!progressive);
          changeExplode(slider.value);
        },
      });
    } catch (e) {
      if (!disposed && ticket === token) {
        host.dataset.partState = "error";
        main.querySelector(".part-view-status").textContent =
          "Не удалось открыть сборку";
      }
    }
  }
  for (const b of main.querySelectorAll('button[data-vehicle-view]')) b.onclick = () => {
    disposeViewer?.setVehicleView?.(b.dataset.vehicleView);
    for (const k of main.querySelectorAll('button[data-vehicle-view]')) k.setAttribute('aria-pressed', String(k === b));
  };
  main.querySelector("#part-retry").onclick = launch;
  update(false);
  launch();
  scrollTo(0, 0);
  return () => {
    disposed = true;
    ++token;
    disposeViewer?.();
  };
}
