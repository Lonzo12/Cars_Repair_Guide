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
  "engine.oil.filler_cap": {
    title: "Крышка горловины",
    file: "oil-filler-cap.glb",
  },
  "engine.oil.filler_gasket": {
    title: "Прокладка крышки",
    file: "oil-filler-gasket.glb",
  },
  "engine.oil.level_gauge": { title: "Щуп", file: "oil-level-gauge.glb" },
  "engine.oil.level_guide": {
    title: "Направляющая щупа",
    file: "oil-level-guide.glb",
  },
};
const filter = "engine.oil.filter";
const plug = "engine.oil.drain_plug";
const washer = "engine.oil.drain_washer";
const cap = "engine.oil.filler_cap";
const seal = "engine.oil.filler_gasket";
const gauge = "engine.oil.level_gauge";
const guide = "engine.oil.level_guide";
// All transform values use metres and radians. Local instructional arrangements,
// not calibrated factory mounting locations, torque, displacement or oil level.
export const oilScenes = [
  { mode: 0, title: "Подготовка автомобиля", info: "Общий вид автомобиля." },
  {
    mode: 5,
    title: "Маслозаливная крышка",
    ids: [cap, seal],
    direction: [1.2, 1.0, 1.5],
    transforms: { [seal]: { position: [0, -0.027, 0] } },
    info: "Крышка и её отдельное уплотнение. Снимите крышку с горловины; её точное положение можно уточнить в заводском руководстве. В этой сцене уплотнение разнесено для осмотра, его не требуется снимать при каждой замене масла.",
  },
  {
    mode: 5,
    title: "Сливная пробка и шайба",
    ids: [plug, washer],
    direction: [1.2, 1.0, 1.5],
    transforms: { [washer]: { position: [0, 0.008, 0] } },
    info: "Вращение и снятие пробки относительно шайбы. Поддон в этой сцене не показан; расстояния и угол вращения условные.",
    motion: {
      title: "Снятие пробки",
      labelStart: "Совмещены",
      labelEnd: "Разнесены",
      items: {
        [plug]: { offset: [0, -0.018, 0], rotation: [0, -Math.PI * 2, 0] },
      },
    },
  },
  {
    mode: 5,
    title: "Пробка, шайба и фильтр",
    ids: [plug, washer, filter],
    direction: [1.3, -1.2, 2],
    transforms: {
      [plug]: { position: [-0.048, 0, 0] },
      [washer]: { position: [-0.048, 0.039, 0] },
      [filter]: { position: [0.033, 0, 0], rotation: [Math.PI / 2, 0, 0] },
    },
    info: "Осмотрите посадочную сторону фильтра и уплотнительную шайбу. Места крепления на двигателе ещё не сверены.",
  },
  {
    mode: 5,
    title: "Проверка уровня щупом",
    ids: [gauge, guide],
    direction: [0.15, 0.05, 2],
    fitScale: 1.35,
    transforms: {
      [gauge]: { rotation: [0, 0, -Math.PI / 4] },
      [guide]: { rotation: [0, 0, -Math.PI / 4] },
    },
    focus: {
      part: gauge,
      node: "illustrative_level_mark",
      title: "Крупно: метки щупа",
      direction: [0.1, 0, 2],
    },
    info: "Выньте щуп из направляющей, протрите, вставьте до упора и выньте повторно. Ползунок показывает извлечение и обратную установку; направляющая показана локальным прямым участком, метки и размеры условные. Для чтения уровня используйте метки настоящего щупа.",
    motion: {
      title: "Извлечение щупа",
      labelStart: "Вставлен",
      labelEnd: "Вынут",
      items: {
        [gauge]: { offset: [0.39 / Math.sqrt(2), 0.39 / Math.sqrt(2), 0] },
      },
    },
  },
  {
    mode: 5,
    title: "Проверка деталей",
    ids: [plug, washer, filter],
    direction: [1.2, -0.6, 2],
    transforms: {
      [plug]: { position: [-0.048, 0, 0] },
      [washer]: { position: [-0.048, 0.039, 0] },
      [filter]: { position: [0.033, 0, 0], rotation: [Math.PI / 2, 0, 0] },
    },
    info: "Осмотрите поверхности уплотнения. Модель не определяет момент затяжки или расположение утечки. Дополнительно повторите проверку уровня на предыдущем шаге.",
  },
];
export function getStepScene(guideId, n) {
  return guideId === "oil" ? oilScenes[n] || null : null;
}
