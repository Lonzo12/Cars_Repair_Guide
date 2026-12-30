// Each descriptor selects an actual model or a clearly marked contextual view.
// Stable part IDs are independent of step numbers and vehicle-specific assets.
export const serviceParts = {
  "engine.oil.filter": {
    title: "Масляный фильтр",
    file: "oil-filter-w68-3.glb",
  },
  "engine.oil.drain_plug": {
    title: "Сливная пробка",
    file: "drain-plug-m49.glb",
  },
  "engine.oil.drain_washer": { title: "Шайба", file: "drain-washer.glb" },
};
const filter = "engine.oil.filter";
const plug = "engine.oil.drain_plug";
const washer = "engine.oil.drain_washer";
export const oilScenes = [
  { mode: 0, title: "Подготовка автомобиля", info: "Общий вид автомобиля." },
  {
    mode: 3,
    title: "Доступ к мотору",
    info: "Обзор моторного отсека. Точные места крышки и поддона ещё не сверены.",
  },
  {
    mode: 5,
    title: "Сливная пробка и шайба",
    ids: [plug, washer],
    direction: [1.2, 1.0, 1.5],
    info: "Разнесённый вид пробки и уплотнительной шайбы. Это демонстрация деталей, не положение на машине.",
  },
  {
    mode: 5,
    title: "Пробка, шайба и фильтр",
    ids: [plug, washer, filter],
    direction: [1.3, -1.2, 2],
    info: "Осмотрите посадочную сторону фильтра и уплотнительную шайбу. Места крепления на двигателе ещё не сверены.",
  },
  {
    mode: 3,
    title: "Заполнение системы",
    info: "Обзор двигателя. Отдельные 3D-модели крышки и щупа ещё не готовы.",
  },
  {
    mode: 5,
    title: "Проверка деталей",
    ids: [plug, washer, filter],
    direction: [1.2, -0.6, 2],
    info: "Осмотрите поверхности уплотнения. Модель не определяет момент затяжки или расположение утечки.",
  },
];
export function getStepScene(guideId, n) {
  return guideId === "oil" ? oilScenes[n] || null : null;
}
