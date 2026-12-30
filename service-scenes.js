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
  "engine.oil.pan": { title: "Поддон двигателя", file: "oil-pan.glb" },
  "engine.air.filter": {
    title: "Воздушный фильтр",
    file: "air-filter-a1165.glb",
  },
  "engine.air.case": { title: "Нижний корпус", file: "air-cleaner-case.glb" },
  "engine.air.cap": { title: "Верхняя крышка", file: "air-cleaner-cap.glb" },
  "engine.air.clip": { title: "Защёлка", file: "air-cleaner-clip.glb" },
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
const pan = "engine.oil.pan";
const airFilter = "engine.air.filter";
const airCase = "engine.air.case";
const airCap = "engine.air.cap";
const airClip = "engine.air.clip";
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
    title: "Слив масла из поддона",
    ids: [pan, plug, washer],
    direction: [1.15, -1.2, 1.3],
    fitScale: 1.5,
    localFocus: { part: pan, node: "drain_boss", padding: 0.014 },
    transforms: {
      [plug]: { position: [-0.12, -0.1396, -0.04] },
      [washer]: { position: [-0.12, -0.1316, -0.04] },
    },
    info: "Крупный план сливного отверстия в нижней части поддона. Ползунок показывает извлечение пробки и шайбы, после чего отверстие видно. Выберите «Поддон двигателя», чтобы осмотреть его целиком. Точная форма, положение и ход резьбы условные; перед ремонтом сверьте поддон и пробку с машиной.",
    motion: {
      title: "Снятие пробки",
      labelStart: "Установлена",
      labelEnd: "Снята",
      items: {
        [plug]: { offset: [0, -0.042, 0], rotation: [0, -Math.PI * 2, 0] },
        [washer]: { offset: [0, -0.025, 0], from: 0.3 },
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
// The case layout is reconstructed locally from the catalogue illustration.
// The clips are repeated instances of one independent asset, not duplicate files.
const airIds = [airCase, airCap, airFilter, airClip];
const clipPose = (angle = 0) =>
  [-0.063, 0.063].map((x) => ({
    position: [x, -0.027, 0.101],
    rotation: [angle, 0, 0],
  }));
const airBase = {
  mode: 5,
  ids: airIds,
  direction: [1.2, 0.8, 1.6],
  fitScale: 1.35,
  instances: { [airClip]: clipPose() },
};
export const airScenes = [
  {
    ...airBase,
    title: "Корпус воздушного фильтра",
    info: "Сборка нижнего корпуса, крышки, фильтрующего элемента и защёлок. Отдельно доступен каждый элемент. Для обзора моторного отсека выберите «Мотор». Форма короба и расположение на автомобиле ориентировочные.",
  },
  {
    ...airBase,
    title: "Открытие корпуса",
    info: "Сначала освободите фиксаторы, затем приподнимите крышку. Движение показано на условной местной сборке; патрубки и проводка на автомобиле требуют свободного хода.",
    motion: {
      title: "Открытие крышки",
      labelStart: "Закрыто",
      labelEnd: "Открыто",
      items: {
        [airClip]: { rotation: [0.85, 0, 0], to: 0.35 },
        [airCap]: { offset: [0, 0.145, 0], from: 0.35 },
      },
    },
  },
  {
    ...airBase,
    title: "Извлечение фильтра",
    transforms: { [airCap]: { position: [0, 0.165, 0] } },
    instances: { [airClip]: clipPose(0.85) },
    info: "Поднимите элемент из посадочного места. Сравните его размер и контур уплотнения с новым. Модель A-1165 имеет указанный производителем внешний габарит 180 × 167 × 51 мм; форма внутренних складок ориентировочная.",
    motion: {
      title: "Извлечение элемента",
      labelStart: "В корпусе",
      labelEnd: "Вынут",
      items: { [airFilter]: { offset: [0, 0.09, 0] } },
    },
  },
  {
    ...airBase,
    title: "Установка фильтра и крышки",
    transforms: {
      [airCap]: { position: [0, 0.165, 0] },
      [airFilter]: { position: [0, 0.09, 0] },
    },
    instances: { [airClip]: clipPose(0.85) },
    info: "Сначала уложите элемент и его уплотнение без перекоса, затем закройте крышку и фиксаторы. Не применяйте силу. Точные размеры короба, вид защёлок и положение креплений нужно проверить на машине.",
    motion: {
      title: "Сборка корпуса",
      labelStart: "Разобрано",
      labelEnd: "Собрано",
      items: {
        [airFilter]: { offset: [0, -0.09, 0], to: 0.4 },
        [airCap]: { offset: [0, -0.165, 0], from: 0.4, to: 0.8 },
        [airClip]: { rotation: [-0.85, 0, 0], from: 0.8 },
      },
    },
  },
  {
    ...airBase,
    title: "Проверка закрытого корпуса",
    info: "Осмотрите стык верхней и нижней частей; фильтр и уплотнение должны быть внутри, фиксаторы закрыты. Осмотрите фактические соединения впуска и хомуты по заводскому руководству. Патрубки пока не смоделированы.",
  },
];
const scenesByGuide = { oil: oilScenes, filter: airScenes };
export function getStepScene(guideId, n) {
  return scenesByGuide[guideId]?.[n] || null;
}
