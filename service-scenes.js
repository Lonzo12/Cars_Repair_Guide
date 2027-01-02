import { Vector3, Quaternion, Euler } from "three";
import {
  DEFAULT_VEHICLE_ID,
  getAssembly,
  getPart,
  assemblyInstances,
} from "./vehicle-registry.js";

// Stable part IDs are independent of step numbers and vehicle-specific assets.
export const serviceParts = {
  "engine.ignition.spark_plug": {
    title: "Свеча зажигания",
    file: "ignition-spark-plug.glb",
  },
  "engine.ignition.lead_1": { title: "Провод №1", file: "ignition-lead-1.glb" },
  "engine.ignition.lead_2": { title: "Провод №2", file: "ignition-lead-2.glb" },
  "engine.ignition.lead_3": { title: "Провод №3", file: "ignition-lead-3.glb" },
  "engine.ignition.lead_4": { title: "Провод №4", file: "ignition-lead-4.glb" },
  "context.ignition.socket": {
    title: "Свечная головка",
    file: "ignition-socket-context.glb",
  },
  "context.ignition.seat": {
    title: "Местный разрез колодца",
    file: "ignition-seat-context.glb",
  },
  "context.oil.drain_seat": {
    title: "Посадка сливной пробки",
    file: "oil-drain-seat-context.glb",
  },
  "engine.oil.head_cover": {
    title: "Клапанная крышка",
    file: "oil-cylinder-head-cover.glb",
  },
  "engine.oil.head_cover_gasket": {
    title: "Прокладка клапанной крышки",
    file: "oil-cylinder-head-cover-gasket.glb",
  },
  "engine.oil.spark_tube_gasket": {
    title: "Уплотнение свечной трубки",
    file: "oil-spark-tube-gasket.glb",
  },
  "engine.oil.cover_cap_nut": {
    title: "Колпачковая гайка",
    file: "oil-cover-cap-nut.glb",
  },
  "engine.oil.cover_seal_washer": {
    title: "Уплотнительная шайба крышки",
    file: "oil-cover-seal-washer.glb",
  },
  "engine.oil.filter_union": {
    title: "Штуцер масляного фильтра",
    file: "oil-filter-union.glb",
  },
  "engine.oil.pressure_switch": {
    title: "Датчик давления масла",
    file: "oil-pressure-switch.glb",
  },
  "context.oil.filter_mount": {
    title: "Посадка фильтра на блоке",
    file: "oil-filter-mount-context.glb",
  },
  "context.oil.preparation": {
    title: "Ровная площадка и упоры",
    file: "oil-preparation-context.glb",
  },
  "context.oil.drain_tray": {
    title: "Ёмкость для отработки",
    file: "oil-drain-tray-context.glb",
  },
  "context.oil.drain_stream": {
    title: "Условный слив",
    file: "oil-drain-stream-context.glb",
  },
  "context.oil.funnel": {
    title: "Воронка для масла",
    file: "oil-funnel-context.glb",
  },
  "context.oil.pour_stream": {
    title: "Условная заливка",
    file: "oil-pour-context.glb",
  },
  "context.oil.warning": {
    title: "Лампа давления (условно)",
    file: "oil-warning-context.glb",
  },

  "body.washer.reservoir": {
    title: "Бачок омывателя",
    file: "washer-reservoir.glb",
  },
  "body.washer.cap": {
    title: "Крышка бачка",
    file: "washer-reservoir-cap.glb",
  },
  "body.washer.grommet": {
    title: "Втулка насоса",
    file: "washer-pump-grommet.glb",
  },
  "body.washer.pump_front": {
    title: "Одновыходной насос (вариант)",
    file: "washer-front-pump.glb",
  },
  "body.washer.pump_dual": {
    title: "Общий двухвыходной насос",
    file: "washer-dual-pump.glb",
  },
  "body.washer.hose_main": {
    title: "Основной шланг",
    file: "washer-hose-main.glb",
  },
  "body.washer.tee": { title: "Разветвитель", file: "washer-tee.glb" },
  "body.washer.branch1_a": {
    title: "Шланг ветви 1А",
    file: "washer-hose-branch1-a.glb",
  },
  "body.washer.inline_joint": {
    title: "Прямой соединитель",
    file: "washer-inline-joint.glb",
  },
  "body.washer.branch1_b": {
    title: "Шланг ветви 1Б",
    file: "washer-hose-branch1-b.glb",
  },
  "body.washer.branch2_a": {
    title: "Шланг ветви 2А",
    file: "washer-hose-branch2-a.glb",
  },
  "body.washer.elbow": {
    title: "Угловой соединитель",
    file: "washer-elbow.glb",
  },
  "body.washer.branch2_b": {
    title: "Шланг ветви 2Б",
    file: "washer-hose-branch2-b.glb",
  },
  "body.washer.nozzle": { title: "Форсунка", file: "washer-nozzle.glb" },
  "body.washer.repair_hose": {
    title: "Участок шланга",
    file: "washer-repair-hose.glb",
  },
  "body.washer.clip": { title: "Клипса шланга", file: "washer-route-clip.glb" },
  "context.washer.fluid": {
    title: "Условный уровень",
    file: "washer-fluid-context.glb",
  },
  "context.washer.brush": {
    title: "Мягкая щётка",
    file: "washer-brush-context.glb",
  },
  "context.washer.glass": {
    title: "Участок стекла",
    file: "washer-spray-glass-context.glb",
  },
  "context.washer.spray": {
    title: "Условные струи",
    file: "washer-spray-context.glb",
  },

  "electric.headlamp.h4": { title: "Лампа H4", file: "headlamp-h4.glb" },
  "electric.headlamp.boot": {
    title: "Резиновый чехол",
    file: "headlamp-dust-boot.glb",
  },
  "electric.headlamp.connector": {
    title: "Колодка H4",
    file: "headlamp-h4-connector.glb",
  },
  "electric.headlamp.holder": {
    title: "Посадочное место лампы",
    file: "headlamp-bulb-holder.glb",
  },
  "electric.headlamp.spring": {
    title: "Фиксирующая пружина",
    file: "headlamp-retaining-spring.glb",
  },
  "electric.headlamp.case_lh": {
    title: "Левый корпус фары",
    file: "headlamp-housing-lh.glb",
  },
  "electric.headlamp.lens_lh": {
    title: "Рассеиватель фары",
    file: "headlamp-lens-lh.glb",
  },
  "electric.headlamp.reflectors_lh": {
    title: "Отражатели фары",
    file: "headlamp-reflectors-lh.glb",
  },

  "electric.headlamp.lens_gasket_lh": { title: "Уплотнитель рассеивателя", file: "body-lamp-lens-gasket-lh.glb" },
  "electric.headlamp.turn_bulb": { title: "Лампа поворота", file: "body-lamp-turn-bulb.glb" },
  "electric.headlamp.turn_socket": { title: "Патрон поворота", file: "body-lamp-turn-socket.glb" },
  "electric.headlamp.position_bulb": { title: "Лампа габарита", file: "body-lamp-position-bulb.glb" },
  "electric.headlamp.position_socket": { title: "Патрон габарита", file: "body-lamp-position-socket.glb" },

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
  "engine.electrical.sensor_air_temp_body": { title: "Корпус датчика температуры воздуха", file: "vacuum-air-temp-body.glb" },
  "engine.electrical.sensor_air_temp_element": { title: "Чувствительный элемент датчика воздуха", file: "vacuum-air-temp-element.glb" },
  "engine.electrical.sensor_air_temp_connector": { title: "Разъём датчика воздуха", file: "vacuum-air-temp-connector.glb" },
  "engine.electrical.sensor_air_temp_grommet": { title: "Уплотняющая втулка датчика воздуха", file: "vacuum-air-temp-grommet.glb" },
  "engine.air.clip": { title: "Защёлка", file: "air-cleaner-clip.glb" },
  "engine.air.hose": { title: "Патрубок", file: "air-intake-hose.glb" },
  "engine.air.hose_clamp": {
    title: "Хомут патрубка",
    file: "air-hose-clamp.glb",
  },
  "engine.air.inlet": {
    title: "Впускной воздуховод",
    file: "air-inlet-snorkel.glb",
  },
  "engine.air.resonator": { title: "Резонатор", file: "air-resonator.glb" },
  "engine.air.hardware_inlet_bracket": {
    title: "Кронштейн воздуховода",
    file: "air-hardware-inlet-bracket.glb",
  },
  "engine.air.hardware_connector_bracket": {
    title: "Кронштейн соединителя",
    file: "air-hardware-connector-bracket.glb",
  },
  "engine.air.hardware_resonator_clamp": {
    title: "Хомут резонатора",
    file: "air-hardware-resonator-clamp.glb",
  },
  "engine.air.hardware_bolt_m6_short": {
    title: "Болт воздуховода",
    file: "air-hardware-bolt-m6-short.glb",
  },
  "engine.air.hardware_bolt_m6_case": {
    title: "Болт корпуса",
    file: "air-hardware-bolt-m6-case.glb",
  },
  "engine.air.hardware_bolt_m8_bracket": {
    title: "Болт кронштейна",
    file: "air-hardware-bolt-m8-bracket.glb",
  },
  "engine.air.hardware_nut_m6": {
    title: "Гайка кронштейна",
    file: "air-hardware-nut-m6.glb",
  },
  "electric.battery.unit": {
    title: "Аккумулятор B19R",
    file: "battery-b19r.glb",
  },
  "electric.battery.tray": { title: "Площадка", file: "battery-carrier.glb" },
  "electric.battery.hold_down": {
    title: "Прижимная планка",
    file: "battery-hold-down.glb",
  },
  "electric.battery.rod_a": {
    title: "Тяга №1",
    file: "battery-clamp-rod-a.glb",
  },
  "electric.battery.rod_b": {
    title: "Тяга №2",
    file: "battery-clamp-rod-b.glb",
  },
  "electric.battery.nut": {
    title: "Гайка прижима",
    file: "battery-clamp-nut.glb",
  },
  "electric.battery.positive": {
    title: "Плюсовая клемма",
    file: "battery-terminal-positive.glb",
  },
  "electric.battery.negative": {
    title: "Минусовая клемма",
    file: "battery-terminal-negative.glb",
  },
  "electric.battery.cover": {
    title: "Колпачок плюса",
    file: "battery-positive-cover.glb",
  },
  "body.wiper.frame_rh": {
    title: "Рама 550 мм",
    file: "wiper-frame-rh550.glb",
  },
  "body.wiper.frame_lh": {
    title: "Рама 450 мм",
    file: "wiper-frame-lh450.glb",
  },
  "body.wiper.rubber_rh": {
    title: "Резинка 550 мм",
    file: "wiper-rubber-rh550.glb",
  },
  "body.wiper.rubber_lh": {
    title: "Резинка 450 мм",
    file: "wiper-rubber-lh450.glb",
  },
  "body.wiper.rail_rh": { title: "Рельс 550", file: "wiper-rail-rh550.glb" },
  "body.wiper.rail_lh": { title: "Рельс 450", file: "wiper-rail-lh450.glb" },
  "body.wiper.arm_rh": { title: "Правый поводок", file: "wiper-arm-rh.glb" },
  "body.wiper.arm_lh": { title: "Левый поводок", file: "wiper-arm-lh.glb" },
  "body.wiper.adapter": {
    title: "Адаптер крючка",
    file: "wiper-hook-adapter.glb",
  },
  "body.wiper.tab": {
    title: "Язычок фиксатора",
    file: "wiper-release-tab.glb",
  },
  "body.wiper.arm_nut": { title: "Гайка поводка", file: "wiper-arm-nut.glb" },
  "body.wiper.arm_cap": {
    title: "Колпачок поводка",
    file: "wiper-arm-cap.glb",
  },
  "context.wiper.protection": {
    title: "Полотенце и стекло",
    file: "wiper-protection-context.glb",
  },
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
const airHose = "engine.air.hose";
const airHoseClamp = "engine.air.hose_clamp";
const airInlet = "engine.air.inlet";
const airRes = "engine.air.resonator";
const battery = "electric.battery.unit";
const tray = "electric.battery.tray";
const hold = "electric.battery.hold_down";
const rodA = "electric.battery.rod_a";
const rodB = "electric.battery.rod_b";
const nut = "electric.battery.nut";
const posTerm = "electric.battery.positive";
const negTerm = "electric.battery.negative";
const posCover = "electric.battery.cover";
const wFR = "body.wiper.frame_rh",
  wFL = "body.wiper.frame_lh";
const wRR = "body.wiper.rubber_rh",
  wRL = "body.wiper.rubber_lh";
const wRailR = "body.wiper.rail_rh",
  wRailL = "body.wiper.rail_lh";
const wArmR = "body.wiper.arm_rh",
  wArmL = "body.wiper.arm_lh";
const wAdapter = "body.wiper.adapter",
  wTab = "body.wiper.tab";
const wNut = "body.wiper.arm_nut",
  wCap = "body.wiper.arm_cap",
  wProtection = "context.wiper.protection";
// Local visual assemblies; shared dimensions are illustrative, not factory
// service tolerances, vehicle-specific lifting points, torque or pressure data.
const headCover = "engine.oil.head_cover";
const headGasket = "engine.oil.head_cover_gasket";
const tubeSeal = "engine.oil.spark_tube_gasket";
const coverNut = "engine.oil.cover_cap_nut";
const coverWash = "engine.oil.cover_seal_washer";
const filterUnion = "engine.oil.filter_union";
const pressureSwitch = "engine.oil.pressure_switch";
const filterMount = "context.oil.filter_mount";
const preparation = "context.oil.preparation";
const drainTray = "context.oil.drain_tray";
const drainStream = "context.oil.drain_stream";
const funnel = "context.oil.funnel";
const pourStream = "context.oil.pour_stream";
const oilWarning = "context.oil.warning";
const drainSeat = "context.oil.drain_seat";
const oilPose = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => ({
  position: [x, y, z],
  rotation: [rx, ry, rz],
});
const coverFasteners = [
  [-0.134, -0.048],
  [0.043, -0.048],
  [0.173, -0.048],
  [-0.125, 0.05],
  [0.067, 0.05],
  [0.113, 0.05],
];
const capClosed = oilPose(-0.174, 0.0745, -0.048);
const sealClosed = oilPose(-0.174, 0.072, -0.048);
const coverInst = {
  [tubeSeal]: [-0.135, -0.047, 0.041, 0.129].map((x) => oilPose(x, 0.048, 0)),
  [coverNut]: coverFasteners.map(([x, y]) => oilPose(x, 0.0536, -y)),
  [coverWash]: coverFasteners.map(([x, y]) => oilPose(x, 0.0515, -y)),
};
const capOpenMotion = {
  segments: [
    { offset: [0, 0.025, 0], rotation: [0, -Math.PI * 2, 0], to: 0.6 },
    { offset: [-0.066, 0.007, 0], from: 0.6 },
  ],
};
const oilFilterPose = oilPose(0.1, 0.025, -0.001, -Math.PI / 2);
const oilMounted = {
  [drainSeat]: oilPose(-0.075, 0.025, 0, Math.PI / 2),
  [plug]: oilPose(-0.075, 0.025, -0.0094, Math.PI / 2),
  [washer]: oilPose(-0.075, 0.025, -0.0014, Math.PI / 2),
  [filterMount]: oilPose(0.1, 0.025, 0, -Math.PI / 2),
  [filterUnion]: oilPose(0.1, 0.025, 0, -Math.PI / 2),
  [filter]: oilFilterPose,
};
const oilMountIds = [drainSeat, plug, washer, filterMount, filterUnion, filter];
export const oilScenes = [
  {
    mode: 5,
    ids: [preparation],
    title: "Подготовка на ровной площадке",
    direction: [0.8, 0.55, 1.5],
    fitScale: 1.2,
    info: "Условный участок колеса на ровной площадке с двумя упорами. Не схема подъёма или точек опоры. Включите P и стояночный тормоз, заглушите двигатель, дайте маслу и выпуску остыть. Проверьте вязкость, объём и моменты по руководству; не работайте под автомобилем на одном домкрате.",
  },
  {
    mode: 5,
    title: "Открытие маслозаливной горловины",
    ids: [headCover, headGasket, tubeSeal, coverWash, coverNut, cap, seal],
    transforms: {
      [cap]: capClosed,
      [seal]: sealClosed,
      [headGasket]: oilPose(0, -0.002, 0),
    },
    instances: coverInst,
    direction: [-1.05, 0.8, 1.45],
    fitScale: 1.28,
    localFocus: {
      part: headCover,
      node: "open_filler_neck",
      padding: 0.013,
      exclude: [headGasket, tubeSeal, coverNut, coverWash],
    },
    info: "Отдельная клапанная крышка 11201-11030 по каталогу и фотографии EXZ10; полая горловина, прокладка, крепёж и четыре уплотнения свечных трубок. Очистите область и выверните маслозаливную крышку. Её прокладка остаётся с крышкой; клапанную крышку и свечные уплотнения при обычной замене масла не снимайте. Пользуйтесь ямой или подъёмником с фиксаторами; точные контуры и резьба условны.",
    motion: {
      title: "Отвернуть и снять крышку",
      labelStart: "Закрыта",
      labelEnd: "Горловина открыта",
      items: { [cap]: capOpenMotion, [seal]: capOpenMotion },
    },
  },
  {
    mode: 5,
    title: "Слив масла в ёмкость",
    ids: [pan, plug, washer, drainTray, drainStream],
    direction: [1.25, -0.3, 1.5],
    fitScale: 1.22,
    localFocus: {
      part: pan,
      node: "drain_boss",
      padding: 0.014,
      exclude: [drainTray],
    },
    transforms: {
      [plug]: oilPose(-0.12, -0.1396, -0.04),
      [washer]: oilPose(-0.12, -0.1316, -0.04),
      [drainTray]: oilPose(-0.12, -0.234, -0.04),
      [drainStream]: oilPose(-0.12, -0.132, -0.04),
    },
    info: "Подставьте широкую ёмкость, ослабьте пробку, затем выверните рукой в перчатке и уберите в сторону. После открытия условно показана струя: это не объём, скорость или температура масла. Места и ход резьбы модели ориентировочные; держитесь в стороне от горячего масла.",
    motion: {
      title: "Снятие пробки и слив",
      labelStart: "Установлена",
      labelEnd: "Слив открыт",
      items: {
        [plug]: {
          segments: [
            { offset: [0, -0.042, 0], rotation: [0, -Math.PI * 2, 0], to: 0.6 },
            { offset: [0.047, 0, 0], from: 0.6, to: 0.78 },
          ],
        },
        [washer]: {
          segments: [
            { offset: [0, -0.025, 0], from: 0.22, to: 0.6 },
            { offset: [0.047, 0, 0], from: 0.6, to: 0.78 },
          ],
        },
        [drainStream]: { visibleFrom: 0.78 },
      },
    },
  },
  {
    mode: 5,
    title: "Установка пробки и замена фильтра",
    ids: oilMountIds,
    direction: [1.2, 0.72, -1.45],
    fitScale: 1.17,
    transforms: {
      ...oilMounted,
      [plug]: oilPose(-0.075, 0.025, -0.0514, Math.PI / 2),
      [washer]: oilPose(-0.075, 0.025, -0.0264, Math.PI / 2),
    },
    info: "Один узел — местная посадка сливной пробки, второй — учебная посадка фильтра со сквозным штуцером 90404-19007. Установите новую шайбу и вверните пробку рукой; затяните по спецификации. Затем отверните старый фильтр, проверьте, что старая прокладка снята, смажьте резинку нового и установите по инструкции изготовителя. Модель повторно показывает однотипный фильтр; ориентация и посадочная поверхность блока условны.",
    motion: {
      title: "Пробка → фильтр снять → новый установить",
      labelStart: "Пробка снята",
      labelEnd: "Установлены",
      items: {
        [washer]: { offset: [0, 0, 0.025], to: 0.22 },
        [plug]: {
          offset: [0, 0, 0.042],
          rotation: [0, Math.PI * 2, 0],
          to: 0.24,
        },
        [filter]: {
          segments: [
            {
              offset: [0, 0, -0.09],
              rotation: [0, -Math.PI * 2, 0],
              from: 0.24,
              to: 0.49,
            },
            { offset: [0.043, 0, 0], from: 0.49, to: 0.57 },
            { offset: [-0.043, 0, 0], from: 0.68, to: 0.76 },
            {
              offset: [0, 0, 0.09],
              rotation: [0, Math.PI * 2, 0],
              from: 0.76,
            },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    title: "Заливка через горловину",
    ids: [headCover, cap, seal, funnel, pourStream],
    direction: [-0.75, 0.55, 1.4],
    fitScale: 1.2,
    localFocus: { part: headCover, node: "open_filler_neck", padding: 0.012 },
    transforms: {
      [cap]: oilPose(-0.24, 0.1065, -0.048),
      [seal]: oilPose(-0.24, 0.104, -0.048),
      [funnel]: oilPose(-0.174, 0.105, -0.048),
      [pourStream]: oilPose(-0.174, 0.105, -0.048),
    },
    info: "Учебная воронка в открытой горловине. Условный поток появляется только при заливке и не задаёт объём. На ровно стоящей машине залейте немного меньше указанного в руководстве объёма, выждите и уберите воронку перед проверкой уровня.",
    motion: {
      title: "Заливка и снятие воронки",
      labelStart: "Открытая горловина",
      labelEnd: "Воронка убрана",
      items: {
        [pourStream]: { visibleFrom: 0.05, visibleTo: 0.4 },
        [funnel]: {
          segments: [
            { offset: [0, 0.061, 0], from: 0.4, to: 0.72 },
            { offset: [-0.065, 0, 0], from: 0.72 },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    title: "Проверка уровня щупом",
    ids: [gauge, guide],
    direction: [0.15, 0.05, 2],
    fitScale: 1.18,
    transforms: {
      [gauge]: oilPose(0, 0, 0, 0, 0, -Math.PI / 4),
      [guide]: oilPose(0, 0, 0, 0, 0, -Math.PI / 4),
    },
    focus: {
      part: gauge,
      node: "illustrative_level_mark",
      title: "Крупно: метки щупа",
      direction: [0.1, 0, 2],
    },
    info: "Выньте щуп, протрите его, вставьте до упора и снова выньте. Читайте уровень по фактическим меткам щупа, доливайте малыми порциями. При переливе удалите избыток до запуска. Затем вставьте щуп до упора. На ползунке два извлечения и обратная установка; отметки и локальная направляющая условные.",
    motion: {
      title: "Вынуть → вставить → прочитать → вернуть",
      labelStart: "Вставлен",
      labelEnd: "Возвращён",
      items: {
        [gauge]: {
          segments: [
            { offset: [0.39 / Math.sqrt(2), 0.39 / Math.sqrt(2), 0], to: 0.22 },
            {
              offset: [-0.39 / Math.sqrt(2), -0.39 / Math.sqrt(2), 0],
              from: 0.31,
              to: 0.46,
            },
            {
              offset: [0.39 / Math.sqrt(2), 0.39 / Math.sqrt(2), 0],
              from: 0.46,
              to: 0.68,
            },
            {
              offset: [-0.39 / Math.sqrt(2), -0.39 / Math.sqrt(2), 0],
              from: 0.8,
            },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    title: "Закрытие маслозаливной крышки",
    ids: [headCover, cap, seal],
    direction: [-1.05, 0.8, 1.45],
    fitScale: 1.28,
    localFocus: { part: headCover, node: "open_filler_neck", padding: 0.013 },
    transforms: {
      [cap]: oilPose(-0.24, 0.1065, -0.048),
      [seal]: oilPose(-0.24, 0.104, -0.048),
    },
    info: "После проверки уровня уберите воронку, установите крышку с её уплотнением без перекоса, затяните как предписано изготовителем. Визуальный ход резьбы не задаёт число оборотов или момент затяжки.",
    motion: {
      title: "Установить крышку",
      labelStart: "Открыта",
      labelEnd: "Закрыта",
      items: {
        [cap]: {
          segments: [
            { offset: [0.066, -0.007, 0], to: 0.42 },
            {
              offset: [0, -0.025, 0],
              rotation: [0, Math.PI * 2, 0],
              from: 0.42,
            },
          ],
        },
        [seal]: {
          segments: [
            { offset: [0.066, -0.007, 0], to: 0.42 },
            {
              offset: [0, -0.025, 0],
              rotation: [0, Math.PI * 2, 0],
              from: 0.42,
            },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    title: "Проверка пробки, фильтра и лампы давления",
    ids: [...oilMountIds, pressureSwitch, oilWarning],
    direction: [1.05, 0.55, -1.5],
    fitScale: 1.17,
    transforms: {
      ...oilMounted,
      [pressureSwitch]: oilPose(0.05, -0.045, 0, -Math.PI / 2),
      [oilWarning]: oilPose(-0.065, -0.055, -0.015, -Math.PI / 2),
    },
    info: "Осмотрите фактические стыки пробки и фильтра на течь. Датчик давления и красный символ показаны отдельно, условно; модель не измеряет давление и не воспроизводит приборную панель. На открытом воздухе запустите мотор только после правильной заправки; немедленно заглушите, если лампа не гаснет сразу или появилась течь. После остановки повторите проверку уровня.",
  },
];

// The case layout is reconstructed locally from the catalogue illustration.
// The clips are repeated instances of one independent asset, not duplicate files.
const airIat = [
  "engine.electrical.sensor_air_temp_body",
  "engine.electrical.sensor_air_temp_element",
  "engine.electrical.sensor_air_temp_connector",
  "engine.electrical.sensor_air_temp_grommet",
];
const iatPose = (height=0) => Object.fromEntries(airIat.map((id,j)=>[
  id,{position:[-.060,(j===3?.060:.066)+height,.048]}
]));
const iatMove = (height,timing={}) => Object.fromEntries(airIat.map(id=>[
  id,{offset:[0,height,0],...timing}
]));
const airIds = [airCase, airCap, airFilter, airClip, ...airIat];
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
  transforms: iatPose(),
  instances: { [airClip]: clipPose() },
};
const airHardware = [
  "engine.air.hardware_inlet_bracket",
  "engine.air.hardware_connector_bracket",
  "engine.air.hardware_resonator_clamp",
  "engine.air.hardware_bolt_m6_short",
  "engine.air.hardware_bolt_m6_case",
  "engine.air.hardware_bolt_m8_bracket",
  "engine.air.hardware_nut_m6",
];
const fullAir = {
  ...airBase,
  fitScale: 1.08,
  ids: [...airIds, airHose, airHoseClamp, airInlet, airRes, ...airHardware],
  direction: [1.1, 0.8, 1.8],
  transforms: {
    ...iatPose(),
    [airHose]: { position: [-0.105, 0.031, 0] },
    [airInlet]: { position: [0, -0.067, 0.105] },
    [airRes]: {
      position: [-0.215, 0.035, 0.056],
      rotation: [-Math.PI / 2, 0, 0],
    },
    [airHardware[0]]: {
      position: [0.03, -0.0575, 0.218],
      rotation: [0, Math.PI / 2, 0],
    },
    [airHardware[1]]: {
      position: [-0.167, 0.035, 0.094],
      rotation: [Math.PI / 2, 0, 0],
    },
    [airHardware[2]]: {
      position: [-0.215, 0.035, 0.042],
      rotation: [Math.PI / 2, 0, 0],
    },
    [airHardware[5]]: { position: [0.03, -0.087, 0.17] },
    [airHardware[6]]: {
      position: [-0.134, 0.035, 0.066],
      rotation: [Math.PI / 2, 0, 0],
    },
  },
  instances: {
    [airClip]: clipPose(),
    [airHoseClamp]: [
      { position: [-0.113, 0.031, 0] },
      { position: [-0.277, 0.043, -0.006] },
    ],
    [airHardware[3]]: [
      { position: [0.03, -0.0565, 0.218] },
      { position: [-0.167, 0.035, 0.096], rotation: [Math.PI / 2, 0, 0] },
    ],
    [airHardware[4]]: [
      { position: [-0.083, -0.0795, -0.086] },
      { position: [0.083, -0.0795, 0.086] },
    ],
  },
};
export const airScenes = [
  {
    ...fullAir,
    title: "Воздушный впуск и корпус фильтра",
    info: "Проследите воздуховод, корпус, резонатор и гофрированный патрубок с двумя проволочными хомутами, хомутом резонатора, кронштейнами и крепежом. Каждый элемент можно осмотреть отдельно. Это локальная учебная сборка: точная трассировка по моторному отсеку не подтверждена.",
  },
  {
    ...airBase,
    title: "Открытие корпуса",
    info: "Сначала освободите фиксаторы, затем приподнимите крышку. Датчик температуры воздуха с уплотнением перемещается вместе с крышкой; проводка не показана. Движение показано на условной местной сборке без патрубка для наглядности. Это не указание снять его: проверьте свободный ход проводки и патрубка по руководству.",
    motion: {
      title: "Открытие крышки",
      labelStart: "Закрыто",
      labelEnd: "Открыто",
      items: {
        [airClip]: { rotation: [0.85, 0, 0], to: 0.35 },
        [airCap]: { offset: [0, 0.145, 0], from: 0.35 },
        ...iatMove(.145,{from:.35}),
      },
    },
  },
  {
    ...airBase,
    title: "Извлечение фильтра",
    transforms: { ...iatPose(.165), [airCap]: { position: [0, 0.165, 0] } },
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
      ...iatPose(.165),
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
        ...iatMove(-.165,{from:.4,to:.8}),
        [airClip]: { rotation: [-0.85, 0, 0], from: 0.8 },
      },
    },
  },
  {
    ...fullAir,
    title: "Проверка корпуса и соединений впуска",
    info: "Проверьте стык корпуса, фиксаторы, соединение патрубка, хомуты и крепления. Отдельно осмотрите хомут, патрубок, воздуховод и резонатор. Фактическое расположение и затяжку сверьте с машиной и руководством; учебная сборка не является заводской схемой.",
  },
];
// Standard B19R example, not a measured battery installed in Daniel's car.
// Terminals face +Z; positive right (+X), negative left (-X), per Yuasa R convention.
const installedTerminals = {
  [negTerm]: { position: [-0.066, 0.207, 0.042] },
  [posTerm]: { position: [0.066, 0.207, 0.042], rotation: [0, Math.PI, 0] },
  [posCover]: { position: [0.066, 0.207, 0.042], rotation: [0, Math.PI, 0] },
};
const termDisplacements = {
  [negTerm]: [-0.052, 0.06, 0],
  [posTerm]: [0.052, 0.06, 0],
  [posCover]: [0.033, 0.08, 0.02],
};
const translatePose = (pose, delta) => ({
  ...pose,
  position: pose.position.map((v, i) => v + delta[i]),
});
function terminalOut(key, from, to, lift) {
  const [x, y, z] = termDisplacements[key];
  const mid = (from + to) / 2;
  return {
    segments: [
      { offset: [0, lift, 0], from, to: mid },
      { offset: [x, y - lift, z], from: mid, to },
    ],
  };
}
function terminalIn(key, from, to, lift) {
  const [x, y, z] = termDisplacements[key];
  const mid = (from + to) / 2;
  return {
    segments: [
      { offset: [-x, -(y - lift), -z], from, to: mid },
      { offset: [0, -lift, 0], from: mid, to },
    ],
  };
}
const detachedTerminals = Object.fromEntries(
  Object.entries(installedTerminals).map(([key, pose]) => [
    key,
    translatePose(pose, termDisplacements[key]),
  ]),
);
const terminalIds = [battery, negTerm, posTerm, posCover];
const terminalBase = {
  mode: 5,
  ids: terminalIds,
  direction: [0.45, 1.35, 2],
  fitScale: 1.45,
  localFocus: { part: battery, node: "_post", padding: 0.019 },
  transforms: installedTerminals,
};
const mountingIds = [battery, tray, hold, rodA, rodB, nut];
const mounting = {
  [rodA]: { position: [0, 0, 0.078] },
  [rodB]: { position: [0, 0, -0.078] },
  [hold]: { position: [0, 0.202, 0] },
};
const nutPoses = (dy = 0) =>
  [-0.078, 0.078].map((z) => ({ position: [0, 0.214 + dy, z] }));
export const batteryScenes = [
  {
    mode: 5,
    ids: [battery],
    title: "Сверка аккумулятора и полярности",
    direction: [0.75, 1.0, 1.65],
    fitScale: 1.42,
    info: "Учебный аккумулятор типоразмера B19R: габарит примера GHC-40B19R 187 × 127 × 227 мм. Стандартная комплектация GF-EXZ10 указана как 34B19R, холодный климат — 46B24R. Проверьте свою батарею по маркировке; при взгляде со стороны выводов у R плюс справа. Модель не является рекомендацией по покупке.",
  },
  {
    ...terminalBase,
    title: "Подготовка к отключению питания",
    info: "Перед работой выключите зажигание и потребители, выньте ключ и соблюдайте руководство. На модели показаны подключённые клеммы и красный защитный колпачок; ключ зажигания, изоляция и фактическая проводка пока не моделируются.",
  },
  {
    ...terminalBase,
    title: "Отключение клемм: минус, затем плюс",
    info: "Сначала снимите минусовую клемму, отведите и изолируйте провод. Затем освободите защитный колпачок плюса и снимите плюсовую клемму. Ползунок показывает порядок и условное перемещение коротких участков проводов; не замыкайте выводы инструментом и не снимайте клеммы при работающем двигателе.",
    motion: {
      title: "Отсоединение",
      labelStart: "Подключены",
      labelEnd: "Отсоединены",
      items: {
        [negTerm]: terminalOut(negTerm, 0, 0.36, 0.036),
        [posCover]: terminalOut(posCover, 0.36, 0.61, 0.047),
        [posTerm]: terminalOut(posTerm, 0.61, 1, 0.036),
      },
    },
  },
  {
    mode: 5,
    ids: mountingIds,
    title: "Установка аккумулятора и прижима",
    direction: [1.05, 0.65, 1.75],
    fitScale: 1.45,
    transforms: {
      ...mounting,
      [battery]: { position: [0, 0.12, 0] },
      [hold]: { position: [0, 0.362, 0] },
    },
    instances: { [nut]: nutPoses(0.16) },
    info: "После отключения клемм снимите гайки и прижим, извлеките старую батарею. Ползунок показывает обратную установку: опустите аккумулятор на площадку в прежней ориентации, затем планку и гайки. Две тяги и два экземпляра гаек различимы; их точные размеры, вентиляция и момент затяжки требуют проверки. Не допускайте деформации корпуса.",
    motion: {
      title: "Установка на площадку",
      labelStart: "Разобрано",
      labelEnd: "Закреплено",
      items: {
        [battery]: { offset: [0, -0.12, 0], to: 0.4 },
        [hold]: { offset: [0, -0.16, 0], from: 0.4, to: 0.75 },
        [nut]: {
          offset: [0, -0.16, 0],
          rotation: [0, -Math.PI * 2, 0],
          from: 0.75,
        },
      },
    },
  },
  {
    ...terminalBase,
    ids: [...terminalIds, tray, hold, rodA, rodB, nut],
    title: "Подключение: плюс, затем минус",
    direction: [0.45, 1.35, 2],
    fitScale: 1.45,
    localFocus: {
      part: battery,
      node: "_post",
      padding: 0.019,
      exclude: [tray, hold, rodA, rodB, nut],
    },
    transforms: { ...mounting, ...detachedTerminals },
    instances: { [nut]: nutPoses() },
    info: "Убедитесь, что батарея закреплена. Сначала установите плюсовую клемму, затем защитный колпачок и только после этого минусовую клемму. Проверяйте маркировку на настоящей батарее, отсутствие люфта и затяжку по руководству. Проводка показана только короткими участками, не полной заводской трассировкой.",
    motion: {
      title: "Восстановление питания",
      labelStart: "Отсоединены",
      labelEnd: "Подключены",
      items: {
        [posTerm]: terminalIn(posTerm, 0, 0.36, 0.036),
        [posCover]: terminalIn(posCover, 0.36, 0.63, 0.047),
        [negTerm]: terminalIn(negTerm, 0.63, 1, 0.036),
      },
    },
  },
];
// Conventional hook teaching assembly. Both blade lengths and the type of
// attachment follow the manufacturer fitment table, not a measured arm scan.
const pose = (x = 0, y = 0, z = 0, angle = 0) => ({
  position: [x, y, z],
  rotation: [0, 0, angle],
});
const railPoses = (x = 0, y = 0, z = 0, angle = 0) =>
  [-0.0031, 0.0031].map((d) => pose(x, y, z + d, angle));
const rightBlade = [wArmR, wFR, wRR, wRailR, wAdapter, wTab];
const wiperComparisonIds = [
  wArmR,
  wArmL,
  wFR,
  wFL,
  wRR,
  wRL,
  wRailR,
  wRailL,
  wAdapter,
  wTab,
  wNut,
  wCap,
];
const wiperComparison = {
  mode: 5,
  ids: wiperComparisonIds,
  direction: [0.25, 0.95, 1.8],
  fitScale: 1.3,
  transforms: {
    [wArmR]: pose(0, 0, 0.075),
    [wFR]: pose(0, 0, 0.075),
    [wRR]: pose(0, 0, 0.075),
    [wArmL]: pose(0, 0, -0.075),
    [wFL]: pose(0, 0, -0.075),
    [wRL]: pose(0, 0, -0.075),
  },
  instances: {
    [wRailR]: railPoses(0, 0, 0.075),
    [wRailL]: railPoses(0, 0, -0.075),
    [wAdapter]: [pose(0, 0, 0.075), pose(0, 0, -0.075)],
    [wTab]: [pose(0, 0, 0.075), pose(0, 0, -0.075)],
    [wNut]: [pose(-0.365, 0.019, 0.059), pose(-0.31, 0.019, -0.063)],
    [wCap]: [pose(-0.365, 0.019, 0.059), pose(-0.31, 0.019, -0.063)],
  },
};
const raised = pose(0, 0.24, 0, 0.55);
const wiperDetail = {
  mode: 5,
  ids: rightBlade,
  direction: [1.3, -0.12, 1.75],
  fitScale: 1.32,
  instances: { [wRailR]: railPoses() },
  localFocus: {
    part: wArmR,
    node: "j_hook",
    padding: 0.012,
    exclude: [wFR, wRR, wRailR],
  },
};
// First rotate the blade around its pivot (while holding the arm), press
// the illustrated release tab, slide toward the arm base and clear the hook.
const bladeOut = {
  segments: [
    { rotation: [0, 0, Math.PI / 2], to: 0.28 },
    { offset: [-0.036, 0, 0], from: 0.45, to: 0.76 },
    { offset: [0, 0.032, 0.065], from: 0.76 },
  ],
};
const adapterOut = {
  segments: [
    { offset: [-0.036, 0, 0], from: 0.45, to: 0.76 },
    { offset: [0, 0.032, 0.065], from: 0.76 },
  ],
};
const tabOut = {
  segments: [
    { offset: [0, 0.003, 0], from: 0.28, to: 0.45 },
    ...adapterOut.segments,
  ],
};
const bladeIn = {
  segments: [
    { offset: [0, -0.032, -0.065], to: 0.22 },
    { offset: [0.036, 0, 0], from: 0.22, to: 0.57 },
    { rotation: [0, 0, -Math.PI / 2], from: 0.72 },
  ],
};
const adapterIn = {
  segments: [
    { offset: [0, -0.032, -0.065], to: 0.22 },
    { offset: [0.036, 0, 0], from: 0.22, to: 0.57 },
  ],
};
const tabIn = {
  segments: [
    ...adapterIn.segments,
    { offset: [0, -0.003, 0], from: 0.57, to: 0.72 },
  ],
};
export const wiperScenes = [
  {
    ...wiperComparison,
    title: "Передние щётки и поводки",
    info: "По таблице KIMBLADE для EXZ10/EXZ15 — правая водительская щётка 550 мм и левая пассажирская 450 мм, крепление крючком. Сверьте фактическую длину и замок. Рамки, резинки, пружинные рельсы, поводки и фиксаторы осматриваются отдельно; местная сборка и размеры замка условные.",
  },
  {
    mode: 5,
    ids: [...rightBlade, wProtection],
    title: "Защита стекла и удержание поводка",
    direction: [0.65, 0.9, 1.55],
    fitScale: 1.35,
    transforms: {
      [wArmR]: raised,
      [wFR]: raised,
      [wRR]: raised,
      [wAdapter]: raised,
      [wTab]: raised,
    },
    instances: { [wRailR]: railPoses(0, 0.24, 0, 0.55) },
    info: "Положите плотное полотенце на стекло и аккуратно удерживайте поднятый поводок рукой. Показан неподвижный учебный участок стекла; не отпускайте подпружиненный рычаг. Положение парковки и доступ к нему сверяйте с автомобилем.",
  },
  {
    ...wiperDetail,
    title: "Освобождение щётки из J-крючка",
    info: "Удерживая поводок, поверните рамку поперёк крючка, нажмите язычок, сдвиньте адаптер к основанию поводка и снимите. Язычок выделен оранжевым, пример замка условный: для своего адаптера следуйте инструкции производителя. Выберите деталь для осмотра целиком.",
    motion: {
      title: "Снятие щётки",
      labelStart: "Зафиксирована",
      labelEnd: "Снята",
      items: {
        [wFR]: bladeOut,
        [wRR]: bladeOut,
        [wRailR]: bladeOut,
        [wAdapter]: adapterOut,
        [wTab]: tabOut,
      },
    },
  },
  {
    ...wiperDetail,
    title: "Установка и фиксация щётки",
    transforms: {
      [wFR]: pose(-0.036, 0.032, 0.065, Math.PI / 2),
      [wRR]: pose(-0.036, 0.032, 0.065, Math.PI / 2),
      [wAdapter]: pose(-0.036, 0.032, 0.065),
      [wTab]: pose(-0.036, 0.035, 0.065),
    },
    instances: { [wRailR]: railPoses(-0.036, 0.032, 0.065, Math.PI / 2) },
    info: "Заведите адаптер на крючок, сдвиньте до фиксации и верните рамку в рабочее положение. Удерживая рычаг, слегка потяните щётку обратно для проверки. Замки различаются: ориентируйтесь по упаковке фактической щётки. Повторите на другой стороне, плавно опустите рычаг и проверьте на мокром стекле.",
    motion: {
      title: "Установка щётки",
      labelStart: "Снята",
      labelEnd: "Зафиксирована",
      items: {
        [wFR]: bladeIn,
        [wRR]: bladeIn,
        [wRailR]: bladeIn,
        [wAdapter]: adapterIn,
        [wTab]: tabIn,
      },
    },
  },
];
const hBulb = "electric.headlamp.h4";
const hBoot = "electric.headlamp.boot";
const hSocket = "electric.headlamp.connector";
const hSeat = "electric.headlamp.holder";
const hSpring = "electric.headlamp.spring";
const hCase = "electric.headlamp.case_lh";
const hLens = "electric.headlamp.lens_lh";
const hReflect = "electric.headlamp.reflectors_lh";
const hGasket = "electric.headlamp.lens_gasket_lh";
const hTurn = "electric.headlamp.turn_bulb";
const hTurnSocket = "electric.headlamp.turn_socket";
const hPosition = "electric.headlamp.position_bulb";
const hPositionSocket = "electric.headlamp.position_socket";
const headlampIds = [
  hBulb,
  hBoot,
  hSocket,
  hSeat,
  hSpring,
  hCase,
  hLens,
  hReflect, hGasket, hTurn, hTurnSocket, hPosition, hPositionSocket,
];
const lampBase = {
  mode: 5,
  ids: headlampIds,
  transforms: {
    [hSpring]: pose(-0.029, -0.003, 0),
    [hSocket]: pose(0, -0.0245, 0),
    [hBoot]: pose(0, -0.0012, 0),
    [hTurn]: pose(-0.138, 0.04, -0.021),
    [hTurnSocket]: pose(-0.138, 0.04, -0.021),
    [hPosition]: pose(-0.064, 0.0245, 0.045),
    [hPositionSocket]: pose(-0.064, 0.0245, 0.045),
  },
  displayRotation: [Math.PI / 2, 0, 0],
  displayMirrorX: true,
  mirroredParts: [hCase, hLens, hReflect, hGasket],
  partRotations: Object.fromEntries(
    [hCase, hLens, hReflect, hGasket].map((id) => [id, [Math.PI / 2, 0, 0]]),
  ),
  partDirections: {
    [hBulb]: [1, 0.45, 1.55],
    [hCase]: [0.15, 0.2, -1.6],
    [hLens]: [0.3, 0.2, 1.5],
    [hReflect]: [0.15, 0.2, 1.5],
    [hBoot]: [0.7, -1.4, 0.8],
    [hSocket]: [0.6, 1.1, 0.8],
    [hSeat]: [0.4, -1.4, 0.65],
    [hSpring]: [0.4, -1.4, 0.65],
  },
  direction: [0.15, 0.2, 1.8],
  fitScale: 1.25,
};
const rearDetail = {
  ...lampBase,
  ids: [hSocket, hBoot, hSpring, hBulb, hSeat, hCase],
  direction: [0.65, 0.5, -1.6],
  localFocus: {
    part: hSeat,
    node: "open_metal_seat",
    padding: 0.014,
    exclude: [hCase],
  },
  fitScale: 1.3,
};
const socketOut = [
  { offset: [0, -0.043, 0], to: 0.22 },
  { offset: [0.105, 0, 0], from: 0.22, to: 0.45 },
];
const bootOut = [
  { offset: [0, -0.06, 0], from: 0.45, to: 0.75 },
  { offset: [-0.11, 0, 0], from: 0.75 },
];
export const lampScenes = [
  {
    ...lampBase,
    title: "Левая фара EXZ10 и лампа H4",
    info: "По таблице Stanley для EXZ1# 1999.8–2003.3 — галогенная H4 12 В 60/55 Вт. Сверьте маркировку своей фары. Наглядная левая фара по фотографии EXZ10: корпус, рассеиватель, отражатели, лампа и её крепление можно рассмотреть отдельно. Это не заводской CAD и не расчёт света. Выключите свет, выньте ключ, дайте фаре остыть.",
  },
  {
    ...rearDetail,
    title: "Снятие колодки и резинового чехла",
    info: "Сначала тяните за корпус колодки, освободив имеющийся фиксатор, а не за провод. Затем снимите отдельный резиновый чехол за выступы. Место работы показано сзади фары; короткие провода и положение креплений условные. Не продолжайте с оплавленной колодкой.",
    motion: {
      title: "Открытие заднего доступа",
      labelStart: "Закрыто",
      labelEnd: "Разъём и чехол сняты",
      items: {
        [hSocket]: { segments: socketOut },
        [hBoot]: { segments: bootOut },
      },
    },
  },
  {
    ...rearDetail,
    ids: [hBulb, hSpring, hSeat, hCase],
    direction: [1.25, 0.6, -1.25],
    title: "Фиксатор и смена лампы",
    info: "Удерживая цоколь, нажмите на пружину, выведите её из зацепления и отведите. Извлеките лампу назад. Вставьте новую, совместив три выступа P43t с пазами, затем защёлкните пружину. Модель обозначает замену однотипной лампой; оранжевый участок условно выделяет место освобождения. Не касайтесь стекла пальцами. Точная форма защёлки и её движение могут отличаться.",
    motion: {
      title: "Снятие, установка и фиксация H4",
      labelStart: "Старая лампа",
      labelEnd: "Новая лампа зафиксирована",
      items: {
        [hSpring]: {
          segments: [
            { rotation: [0, 0, -Math.PI * 0.55], to: 0.22 },
            { rotation: [0, 0, Math.PI * 0.55], from: 0.8 },
          ],
        },
        [hBulb]: {
          segments: [
            { offset: [0, -0.088, 0], from: 0.22, to: 0.45 },
            { offset: [0, 0.088, 0], from: 0.56, to: 0.8 },
          ],
        },
      },
    },
  },
  {
    ...rearDetail,
    title: "Закрытие фары после замены",
    transforms: {
      ...lampBase.transforms,
      [hSocket]: pose(0.105, -0.0675, 0),
      [hBoot]: pose(-0.11, -0.0612, 0),
    },
    info: "Установите чехол меткой вверх, расправьте кромки, затем подключите колодку до упора. После сборки уберите инструмент и проверьте ближний и дальний свет на автомобиле перед стеной. Проверка пучка выполняется в реальности, не в модели; при изменении границы обратитесь на регулировку.",
    motion: {
      title: "Установка чехла и колодки",
      labelStart: "Открыто",
      labelEnd: "Закрыто",
      items: {
        [hBoot]: {
          segments: [
            { offset: [0.11, 0, 0], to: 0.24 },
            { offset: [0, 0.06, 0], from: 0.24, to: 0.54 },
          ],
        },
        [hSocket]: {
          segments: [
            { offset: [-0.105, 0, 0], from: 0.54, to: 0.78 },
            { offset: [0, 0.043, 0], from: 0.78 },
          ],
        },
      },
    },
  },
];

const wsTank = "body.washer.reservoir";
const wsCap = "body.washer.cap";
const wsBush = "body.washer.grommet";
const wsPump = "body.washer.pump_dual";
const wsMain = "body.washer.hose_main";
const wsTee = "body.washer.tee";
const wsBranch1a = "body.washer.branch1_a";
const wsJoint = "body.washer.inline_joint";
const wsBranch1b = "body.washer.branch1_b";
const wsBranch2a = "body.washer.branch2_a";
const wsElbow = "body.washer.elbow";
const wsBranch2b = "body.washer.branch2_b";
const wsNozzle = "body.washer.nozzle";
const wsRepair = "body.washer.repair_hose";
const wsClip = "body.washer.clip";
const wsFluid = "context.washer.fluid";
const wsBrush = "context.washer.brush";
const wsGlass = "context.washer.glass";
const wsSpray = "context.washer.spray";
const tankPose = {
  [wsCap]: pose(0.075, 0.233, -0.007),
  [wsBush]: pose(0, 0.027, 0.048),
  [wsPump]: pose(0, 0.027, 0.05),
};
const washerTankSpec = {
  mode: 5,
  ids: [wsTank, wsCap, wsBush, wsPump, wsFluid],
  transforms: tankPose,
  direction: [0.7, 0.65, 1.4],
  fitScale: 1.2,
};
export const washerScenes = [
  {
    ...washerTankSpec,
    title: "Бачок и уровень жидкости",
    info: "Прозрачный учебный бачок 85315-46010 с отдельной крышкой, уплотнением и общим двухвыходным насосом автомобиля с задним дворником. Откройте крышку, чтобы найти горловину со знаком стеклоомывателя. Синий объём — условный уровень, не измерение литров. Проверяйте уровень и сезонность жидкости на автомобиле. Если насос не слышен, нужна диагностика электрики.",
    motion: {
      title: "Открытие крышки",
      labelStart: "Закрыта",
      labelEnd: "Доступ к горловине",
      items: {
        [wsCap]: {
          segments: [
            { offset: [0, 0.036, 0], to: 0.55 },
            { offset: [0.047, 0, 0], from: 0.55 },
          ],
        },
      },
    },
  },
  {
    ...washerTankSpec,
    ids: [
      wsTank,
      wsCap,
      wsBush,
      wsPump,
      wsMain,
      wsTee,
      wsBranch1a,
      wsJoint,
      wsBranch1b,
      wsBranch2a,
      wsElbow,
      wsBranch2b,
      wsNozzle,
      wsClip,
      wsFluid,
    ],
    transforms: {
      ...tankPose,
      [wsTee]: pose(0.148, 0.146, 0.074),
      [wsJoint]: pose(0.205, 0.146, 0.074),
      [wsElbow]: pose(0.148, 0.22, 0.074),
      [wsClip]: pose(0.052, 0.032, 0.074),
    },
    instances: {
      [wsNozzle]: [pose(0.242, 0.168, 0.074), pose(0.242, 0.227, 0.074)],
    },
    title: "Путь жидкости к двум форсункам",
    direction: [0.35, 0.42, 1.6],
    fitScale: 1.17,
    info: "По схеме EXZ10: один общий насос имеет отдельные выходы на переднее и заднее стекло. Здесь показан передний контур от насоса по шлангу и разветвителю к двум форсункам. Локальная учебная раскладка специально компактна, не показывает реальное расположение под капотом и не задаёт длины шлангов. Осмотрите соединения, крепления, мокрые места и перегибы при выключенном зажигании. Каждую модель можно выбрать отдельно.",
  },
  {
    mode: 5,
    ids: [wsJoint, wsRepair, wsNozzle, wsBrush],
    transforms: {
      [wsNozzle]: pose(0.028, 0.047, 0),
      [wsBrush]: {
        position: [0.065, 0.09, 0.029],
        rotation: [Math.PI / 2, 0, 0],
      },
    },
    instances: {
      [wsRepair]: [
        pose(-0.009, 0, 0),
        { position: [0.046, 0, 0], rotation: [0, Math.PI, 0] },
      ],
    },
    title: "Посадка шланга и мягкая очистка",
    info: "Нижняя сборка демонстрирует замену повреждённого участка: надвиньте целый шланг на подходящий целый штуцер до надёжной посадки. Верхняя — мягкую щётку у выходов форсунки. Не используйте иглы или жёсткие предметы; диаметр и прокладку сверяйте по своему автомобилю.",
    direction: [1.05, 0.55, 1.3],
    fitScale: 1.08,
    motion: {
      title: "Соединить и очистить",
      labelStart: "Разъединено",
      labelEnd: "Шланг посажен, щётка отведена",
      items: {
        [wsRepair + "#2"]: { segments: [{ offset: [-0.037, 0, 0], to: 0.42 }] },
        [wsBrush]: {
          segments: [
            { offset: [-0.012, -0.028, -0.01], from: 0.42, to: 0.58 },
            { offset: [0.015, 0, 0], from: 0.58, to: 0.72 },
            { offset: [-0.015, 0, 0], from: 0.72, to: 0.85 },
            { offset: [0.012, 0.028, 0.02], from: 0.85 },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    ids: [wsNozzle, wsGlass, wsSpray],
    instances: {
      [wsNozzle]: [pose(-0.072, 0, 0), pose(0.038, 0, 0)],
    },
    title: "Проверка зоны распыления",
    direction: [0.7, 0.8, -1.65],
    fitScale: 1.2,
    info: "Показан только условный пример попадания жидкости на область стекла. Это не гидравлическая симуляция, не реальная дальность, давление или угол. Уберите инструмент, закройте капот и кратко проверьте распыление на автомобиле. Выключите зажигание, проверьте стыки на течь. Не перегружайте насос повторными попытками без напора.",
  },
];

// Canonical rear washer circuit. Use the exact same physical model
// poses as the vehicle registry. Contexts are aliases, never new parts.
const rearWasherFull = getAssembly(DEFAULT_VEHICLE_ID, "body_washer_rear_line");
function rearWasherScene(filter, props) {
  const instances = {};
  for (const inst of assemblyInstances(rearWasherFull).filter(filter)) {
    const part = getPart(DEFAULT_VEHICLE_ID, inst.partId);
    if (!serviceParts[part.id]) serviceParts[part.id] = {title:part.nameRu,file:part.asset.split("/").at(-1)};
    (instances[part.id] ??= []).push({position:inst.position,rotation:inst.rotation});
  }
  return {mode:5,ids:Object.keys(instances),instances,direction:[-1.1,.85,.95],fitScale:1.15,displayMirrorX:true,...props};
}
washerScenes.push(
  rearWasherScene(i=>i.groupId!=="body-context"&&i.groupId!=="clips",{
    title:"Путь жидкости к заднему стеклу",
    info:"Один общий насос под левой фарой, передняя перегородка, левый порог, задняя часть кузова и гибкий переход к правой петле. Показаны те же полые детали, что в общей компоновке; длина и трасса условные. Можно выбрать отдельный участок шланга или соединитель. Это не гидравлическая симуляция.",
  }),
  rearWasherScene(i=>["hinge-loop","door-joint","door-context-7","body-context-9","body-context-10"].includes(i.id),{
    title:"Гибкий переход к правой петле задней двери",
    direction:[.5,.32,-1.4],
    fitScale:1.3,
    info:"Участок соединён с уже созданным шлангом внутри распашной двери. При осмотре ищите утечку, повреждение и пережатие; перемещение двери и заводская укладка не моделируются. Фактическую длину и свободный ход проверяйте по руководству и на автомобиле.",
  }),
);

// Separate local ignition scene, using the existing four-well cover and
// repeated plug instances. The flexible leads are explicitly staged, not
// a complete vehicle routing diagram or pinout.
const sparkPlug = "engine.ignition.spark_plug";
const sparkLeadIds = [1, 2, 3, 4].map((n) => "engine.ignition.lead_" + n);
const sparkSeat = "context.ignition.seat";
const sparkSocket = "context.ignition.socket";
// The first step uses the exact physical identities and poses of the
// installed illustrative DIS-2 comparison, not a second disconnected layout.
const ignitionFull = getAssembly(DEFAULT_VEHICLE_ID, "ignition_on_head");
const ignitionFullInstances = {};
for (const inst of assemblyInstances(ignitionFull)) {
  const part = getPart(DEFAULT_VEHICLE_ID, inst.partId);
  if (!serviceParts[part.id])
    serviceParts[part.id] = {
      title: part.nameRu,
      file: part.asset.split("/").at(-1),
    };
  (ignitionFullInstances[inst.partId] ??= []).push({
    position: inst.position,
    rotation: inst.rotation,
  });
}
const sparkInfo =
  "Учебный разрез, не заводские посадки и не схема подключения. Сверяйте по номеру кузова и руководству.";
export const ignitionScenes = [
  {
    mode: 5,
    ids: Object.keys(ignitionFullInstances),
    instances: ignitionFullInstances,
    title: "Четыре свечи, провода и две катушки DIS-2",
    direction: [0.8, 1.35, 1.8],
    fitScale: 1.18,
    info:
      "Четыре экземпляра K16TR11, две катушки, провода и отдельный крепёж. Цилиндр №1 со стороны ГРМ; пары 1/4 и 2/3. Маршруты проводов условные; промаркируйте их и работайте по одному цилиндру. " +
      sparkInfo,
  },
  {
    mode: 5,
    ids: [sparkSeat, sparkPlug, sparkLeadIds[0]],
    transforms: { [sparkLeadIds[0]]: oilPose(0, 0.152, 0, 0, -Math.PI / 2, 0) },
    title: "Снятие наконечника",
    localFocus: {
      part: sparkLeadIds[0],
      node: "plug_boot_open_bore",
      padding: 0.012,
    },
    direction: [1.5, 0.65, 1.5],
    fitScale: 1.22,
    info:
      "Удерживайте корпус наконечника и снимите его с колодца, затем очистите область. Показан укороченный учебный разрез колодца крупным планом; для просмотра провода целиком выберите его отдельно. " +
      sparkInfo,
    motion: {
      title: "Снять наконечник",
      labelStart: "Установлен",
      labelEnd: "Отведён",
      items: {
        [sparkLeadIds[0]]: {
          segments: [
            { offset: [0, 0.04, 0], to: 0.58 },
            { offset: [0.055, 0.006, 0], from: 0.58 },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    ids: [sparkSeat, sparkPlug, sparkSocket],
    transforms: { [sparkSocket]: oilPose(0, 0.003, 0) },
    title: "Выворачивание свечи",
    direction: [1.5, 0.46, 1.65],
    fitScale: 1.5,
    info:
      "Головка движется по оси и вращается вместе со свечой после ослабления. Движение пояснительное, не шаг резьбы или момент затяжки. " +
      sparkInfo,
    motion: {
      title: "Вывернуть и поднять",
      labelStart: "Свеча установлена",
      labelEnd: "Свеча снята",
      items: {
        [sparkPlug]: {
          segments: [
            { offset: [0, 0.025, 0], rotation: [0, Math.PI * 2, 0], to: 0.58 },
            { offset: [0, 0.075, 0], from: 0.58 },
          ],
        },
        [sparkSocket]: {
          segments: [
            { offset: [0, 0.025, 0], rotation: [0, Math.PI * 2, 0], to: 0.58 },
            { offset: [0, 0.075, 0], from: 0.58 },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    ids: [sparkPlug],
    title: "Конструкция свечи K16TR11",
    direction: [1.2, 0.1, 1.5],
    fitScale: 1.65,
    info: "DENSO K16TR11 (90919-01192): два боковых электрода, керамический изолятор, металлическая резьба и шайба. Сверьте фактическую модель и состояние новой свечи. Это не шаблон регулировки зазора.",
  },
  {
    mode: 5,
    ids: [sparkSeat, sparkPlug, sparkSocket],
    transforms: {
      [sparkPlug]: oilPose(0, 0.1, 0),
      [sparkSocket]: oilPose(0, 0.103, 0),
    },
    title: "Установка новой свечи",
    direction: [1.5, 0.45, 1.65],
    fitScale: 1.5,
    info:
      "Опустите по оси и наживляйте рукой, затем затяните по руководству. Анимация не рассчитывает момент затяжки. " +
      sparkInfo,
    motion: {
      title: "Опустить и наживить",
      labelStart: "Новая свеча",
      labelEnd: "Установлена",
      items: {
        [sparkPlug]: {
          segments: [
            { offset: [0, -0.075, 0], to: 0.58 },
            {
              offset: [0, -0.025, 0],
              rotation: [0, -Math.PI * 2, 0],
              from: 0.58,
            },
          ],
        },
        [sparkSocket]: {
          segments: [
            { offset: [0, -0.075, 0], to: 0.58 },
            {
              offset: [0, -0.025, 0],
              rotation: [0, -Math.PI * 2, 0],
              from: 0.58,
            },
          ],
        },
      },
    },
  },
  {
    mode: 5,
    ids: [sparkSeat, sparkPlug, sparkLeadIds[0]],
    transforms: {
      [sparkLeadIds[0]]: oilPose(0.055, 0.198, 0, 0, -Math.PI / 2, 0),
    },
    title: "Установка наконечника",
    localFocus: {
      part: sparkLeadIds[0],
      node: "plug_boot_open_bore",
      padding: 0.012,
    },
    direction: [1.5, 0.65, 1.5],
    fitScale: 1.25,
    info:
      "Верните соответствующий промаркированный наконечник; повторите по одному цилиндру. Провод можно отдельно осмотреть целиком. " +
      sparkInfo,
    motion: {
      title: "Вернуть наконечник",
      labelStart: "Отведён",
      labelEnd: "Установлен",
      items: {
        [sparkLeadIds[0]]: {
          segments: [
            { offset: [-0.055, -0.006, 0], to: 0.4 },
            { offset: [0, -0.04, 0], from: 0.4 },
          ],
        },
      },
    },
  },
];

// Rear wiper replacement: original catalogue models and physical poses,
// separately from the front-only tutorial. The illustrated angle and
// separation show general operation, not factory movement or a tested latch.
const rearArm = getAssembly(DEFAULT_VEHICLE_ID, "body_back_wiper_arm");
const rearPhysical = assemblyInstances(rearArm);
const rearPart = (name) => "body.structure.back_blade_" + name;
const rearBladeMoved = new Set(["rubber","backing_rail","main_yoke","secondary_lh","secondary_rh","rocker_pin","adapter_pin","adapter","release_tab"].map(rearPart));
const rearMoving = new Set([...rearBladeMoved, rearPart("arm_shank"), rearPart("hook")]);
const rearHinge = new Vector3(...rearPhysical.find((i) => i.id === "arm-hinge-pin").position);
// Use the model's approximate common-frame hinge axis; do not force a
// specific real service angle or claim spring deformation.
const rearRaise = new Quaternion().setFromAxisAngle(new Vector3(-.6,-.8,0), .38);
const rearOffset = (v) => new Vector3(...v).applyQuaternion(rearRaise).toArray();
const rearSlide = rearOffset([.031,0,0]), rearClear = rearOffset([0,0,-.065]), rearRelease = rearOffset([0,0,-.004]);
function rearPoses({raised=false, detail=false, removed=false}={}) {
  const out = {};
  for (const i of rearPhysical) {
    const part=getPart(DEFAULT_VEHICLE_ID,i.partId);
    if (detail && !rearMoving.has(i.partId)) continue;
    if (raised && i.partId === rearPart("arm_spring")) continue;
    if (!serviceParts[part.id]) serviceParts[part.id]={title:part.nameRu,file:part.asset.split("/").at(-1)};
    const p=new Vector3(...i.position), r=new Quaternion().setFromEuler(new Euler(...i.rotation,"XYZ"));
    if (raised && rearMoving.has(i.partId)) {
      p.sub(rearHinge).applyQuaternion(rearRaise).add(rearHinge);
      r.premultiply(rearRaise);
    }
    if (removed && rearBladeMoved.has(i.partId)) {
      p.add(new Vector3(...rearSlide)).add(new Vector3(...rearClear));
      if (i.partId===rearPart("release_tab")) p.add(new Vector3(...rearRelease));
    }
    (out[i.partId]??=[]).push({position:p.toArray(),rotation:new Euler().setFromQuaternion(r,"XYZ").toArray().slice(0,3)});
  }
  return out;
}
function rearScene(opts,props) {
  const instances=rearPoses(opts);
  return {mode:5,ids:Object.keys(instances),instances,direction:[.35,.27,-1.3],fitScale:1.22,displayMirrorX:true,...props};
}
const rearRemovalMotion={},rearInstallMotion={};
for(const id of rearBladeMoved) {
  const release=id===rearPart("release_tab");
  rearRemovalMotion[id]={segments:[
    ...(release?[{offset:rearRelease,to:.2}]:[]),
    {offset:rearSlide,from:.2,to:.56},{offset:rearClear,from:.56,to:1}
  ]};
  rearInstallMotion[id]={segments:[
    {offset:rearClear.map(x=>-x),to:.45},{offset:rearSlide.map(x=>-x),from:.45,to:.82},
    ...(release?[{offset:rearRelease.map(x=>-x),from:.82}]:[])
  ]};
}
export const rearWiperScenes=[
  rearScene({}, {title:"Задняя щётка 400 мм в положении покоя",info:"EPC EXZ10: поводок 85241-46010, щётка 85242-60050. Номинал 400 мм по таблице применяемости для 2000 года. Сверяйте фактический замок и длину, выключите зажигание."}),
  rearScene({raised:true},{title:"Придерживайте отведённый поводок",info:"Учебная статическая поза: пружина не моделирует деформацию. Не принимайте показанный угол за реальный допустимый ход. Положите полотенце и удерживайте поводок, не оставляйте его без щётки поднятым."}),
  rearScene({raised:true,detail:true},{title:"Освобождение задней щётки",info:"На условном U-крючке показано разнесение щётки и адаптера после освобождения фиксатора. Не точная кинематическая симуляция: сверяйте фактический замок и инструкцию изготовителя. Удерживайте поводок.",motion:{title:"Учебное снятие щётки",labelStart:"Зафиксирована",labelEnd:"Снята",items:rearRemovalMotion}}),
  rearScene({raised:true,detail:true,removed:true},{title:"Возврат щётки к крючку и проверка фиксации",info:"Условный обратный ход модели. Фактический адаптер фиксируйте по его инструкции; проверьте закрепление лёгким движением, опускайте рычаг плавно и проверяйте только на мокром стекле.",motion:{title:"Учебная установка щётки",labelStart:"Снята",labelEnd:"Зафиксирована",items:rearInstallMotion}})
];

// Licence plate-light service uses the registered EXZ10 parts in their
// canonical physical poses, including the actual interior trim and reused
// T10 type. Motion is schematic separation, not a real clip-force model.
const plateCar=getAssembly(DEFAULT_VEHICLE_ID,"vehicle_systems");
const plateWhole=assemblyInstances(plateCar);
const plateGarnish=plateWhole.filter(i=>i.id.startsWith("body-back-garnish/"));
const plateTrim=plateWhole.filter(i=>i.id.startsWith("body-back-trim/"));
const plateCtx=(...ids)=>ids.map(id=>{const i=plateWhole.find(p=>p.id===id);if(!i)throw new Error("Missing licence guide context "+id);return i;});
const platePick=(rows,...names)=>rows.filter(i=>names.some(n=>i.id.endsWith("/"+n)));
const plateOuter=plateCtx("body-back-door/outer-panel","body-back-glazing/pane");
const plateInner=plateCtx("body-back-door/inner-panel","body-back-glazing/pane");
const boardAndClips=plateTrim.filter(i=>i.id.endsWith("/lower-board")||i.id.includes("/board-clip-"));
const garnishFasteners=platePick(plateGarnish,"garnish","garnish-bolt-2","garnish-nut-2","garnish-ring","garnish-clip-lh","garnish-clip-rh");
const rightLight=plateGarnish.filter(i=>i.id.includes("/lamp-")&&(i.id.endsWith("-rh")||i.id.includes("-rh-")));
const bothLights=plateGarnish.filter(i=>i.id.includes("/lamp-"));
function plateScene(rows,props,moving=[],offset=[0,0,0]){
 const instances={},counts={},items={};
 for(const i of rows)counts[i.partId]=(counts[i.partId]||0)+1;
 for(const i of rows){
  const part=getPart(DEFAULT_VEHICLE_ID,i.partId);
  if(!serviceParts[part.id])serviceParts[part.id]={title:part.nameRu,file:part.asset.split("/").at(-1)};
  const arr=instances[i.partId]??=[];arr.push({position:[...i.position],rotation:[...i.rotation]});
  if(moving.some(x=>x.id===i.id)){
   const key=counts[i.partId]>1?i.partId+"#"+arr.length:i.partId;
   items[key]={segments:[{offset:[...offset],from:0,to:1}]};
  }
 }
 const motion=Object.keys(items).length?{title:"Учебное разнесение деталей",labelStart:"Установлено",labelEnd:"Разнесено",items}:undefined;
 return {mode:5,ids:Object.keys(instances),instances,direction:[.3,.2,1.55],fitScale:1.18,displayMirrorX:true,...(motion?{motion}:{}),...props};
}
export const plateLightScenes=[
 plateScene([...plateInner,...plateTrim.filter(i=>i.id.includes("/window-")),...boardAndClips],{title:"Снять нижнюю внутреннюю отделку задней двери",info:"Показана реальная зарегистрированная нижняя панель и её отдельные клипсы; учебное движение в салон после освобождения фиксаторов. Руководство по Raum, стр. 167: сначала снимается нижняя отделочная панель."},boardAndClips,[0,0,.15]),
 plateScene(garnishFasteners,{title:"Центральная гайка и две боковые клипсы",info:"Одна центральная гайка и две боковые клипсы по рисунку стр. 167. Защитите краску; учебное осевое разнесение гайки не симулирует точную резьбу.",fitScale:1.3},platePick(plateGarnish,"garnish-nut-2","garnish-ring"),[0,0,.050]),
 plateScene([...plateOuter,...garnishFasteners,...plateGarnish.filter(i=>i.id.includes("/lamp-lens-"))],{title:"Наружная накладка над номером",info:"После центральной гайки и освобождения двух клипс накладка выводится от двери, без рывков и натяжения провода. Здесь статические детали и условное направление снятия.",direction:[.28,.18,-1.55]},platePick(plateGarnish,"garnish","garnish-bolt-2","garnish-clip-lh","garnish-clip-rh"),[0,0,-.115]),
 plateScene(rightLight,{title:"Извлечь правый фонарь подсветки",info:"Пример правого фонаря. Раздельно видны прозрачный рассеиватель, корпус, патрон, контакты и короткий условный провод. Отсоедините колодку и освободите фонарь по руководству; показанное направление является учебным.",fitScale:1.4},rightLight.filter(i=>i.id.includes("socket")||i.id.includes("terminal")||i.id.includes("lead")),[0,0,.036]),
 plateScene(rightLight.filter(i=>i.id.includes("socket")||i.id.includes("terminal")||i.id.includes("lead")||i.id.includes("bulb")),{title:"Вынуть и сравнить лампу T10 12 В 5 Вт",info:"Использована та же зарегистрированная модель T10, что и в переднем габарите, артикулы 99132-12050 / 90080-81053. Условное осевое снятие лампы, без моделирования защёлки и электрических контактов в работе.",fitScale:1.42},rightLight.filter(i=>i.id.includes("bulb")),[0,0,-.034]),
 plateScene([...plateOuter,...garnishFasteners,...bothLights.filter(i=>i.id.includes("/lamp-lens-")||i.id.includes("/lamp-housing-")||i.id.includes("/lamp-bulb-"))],{title:"Собранные фонари и наружная накладка",info:"Установите оба фонаря, колодки, центр крепления и клипсы в обратном порядке. Верните внутреннюю обшивку; проверьте свет обеих ламп при включённых габаритах. Модель учебная, без фотометрического расчёта.",direction:[.3,.18,-1.6]})
];

// Temporary-spare access uses the registered canonical physical hardware,
// not copies with separate part numbers. Motion deliberately separates
// the visible components; it is not a force, clearance or torque model.
const spareWhole=assemblyInstances(getAssembly(DEFAULT_VEHICLE_ID,"vehicle_systems"));
const spareFind=id=>{const i=spareWhole.find(p=>p.id===id);if(!i)throw Error("Missing spare guide part "+id);return i;};
const sparePan=spareFind("body-floor/rear-pan");
const spareCross=spareFind("body-floor/rear-cross-two");
const spareCover=spareFind("body-spare-deck/cover");
const spareTopClamp=spareFind("body-spare-deck/cover_clamp");
const spareCarrier=spareFind("body-floor/spare-clamp-screw");
const spareAnchor=spareFind("body-floor/spare-clamp-anchor");
const sparePads=spareWhole.filter(i=>i.id.startsWith("body-spare-deck/protector-"));
const spareWheel=spareWhole.filter(i=>i.id.startsWith("body-floor/spare-wheel/"));
const spareTools=spareWhole.filter(i=>i.id.startsWith("body-standard-tools/"));
const spareJack=spareWhole.filter(i=>i.id.startsWith("body-standard-jack/"));
const spareFloor=[sparePan,spareCross,spareAnchor,...sparePads];
const spareAll=[...spareFloor,...spareWheel,spareCarrier,spareCover,spareTopClamp];

const spareAction=(rows,segments)=>Object.fromEntries(rows.map(i=>[i.id,{segments}]));
function spareScene(rows, props, actions={}, initial={}) {
 const instances={}, counts={}, items={};
 for(const i of rows) counts[i.partId]=(counts[i.partId]||0)+1;
 for(const i of rows) {
  const p=getPart(DEFAULT_VEHICLE_ID,i.partId);
  if(!serviceParts[p.id]) serviceParts[p.id]={title:p.nameRu,file:p.asset.split("/").at(-1)};
  const arr=instances[i.partId]??=[],off=initial[i.id]||[0,0,0];
  arr.push({position:i.position.map((q,k)=>q+off[k]),rotation:[...i.rotation]});
  if(actions[i.id]) items[counts[i.partId]>1?i.partId+"#"+arr.length:i.partId]=actions[i.id];
 }
 const motion=Object.keys(items).length?{title:"Учебное движение деталей",labelStart:"Начало",labelEnd:"Завершение",items}:undefined;
 return {mode:5,ids:Object.keys(instances),instances,direction:[1.15,1.1,-1.35],fitScale:1.08,displayMirrorX:true,...(motion?{motion}:{}),...props};
}
const raiseSpare=[0,.28,0],raiseCover=[0,.38,0],raiseCarrier=[0,.27,0],raiseKnob=[0,.12,0];
const toolOverview=[...spareAll,...spareTools,...spareJack];
export const spareAccessScenes=[
 spareScene(toolOverview,{title:"Отсек докатки и штатные инструменты (тип 1)",info:"Показано закрытое отделение и условная укладка инструмента. Выключите двигатель, поставьте АКПП в P, затяните стояночный тормоз. Нижняя иллюстрация на стр. 16 руководства показывает вариант с крышкой. Фактическое положение сумки различается.",fitScale:1.02},spareAction(spareTools,[{offset:[0,.25,0]}])),
 spareScene([sparePan,spareCover,spareTopClamp],{title:"Отдельный круглый фиксатор крышки 64777-32030",info:"По EPC 510121 и руководству стр. 16 снимается отдельно от винта докатки. Вращение и подъём условные, не величина хода резьбы.",direction:[.85,.85,-1.25],localFocus:{part:spareTopClamp.partId,node:"integral_round_disk",padding:.03,exclude:[sparePan.partId,spareCover.partId]},fitScale:1.12},spareAction([spareTopClamp],[{rotation:[0,-Math.PI*2,0],offset:[0,.022,0],to:.55},{offset:[0,.098,0],from:.55}])),
 spareScene([...spareFloor,...spareWheel,spareCarrier,spareCover],{title:"Крышка отделена от фиксатора",info:"Крышка 64770-46011 показана отдельно; вертикальное разнесение иллюстративное, фактический наклон и траектория зависят от обшивки."},spareAction([spareCover],[{offset:raiseCover}])),
 spareScene([...spareFloor,...spareWheel,spareCarrier],{title:"Центральный прижим самого колеса 51900-18010",info:"Прижим докатки имеет штампованную чашку, крылья и верхнюю шпильку под отдельный фиксатор крышки. Резьба и длины учебные, не точные заводские размеры.",localFocus:{part:spareCarrier.partId,node:"integral_two_threaded_ends_and_shank",padding:.04,exclude:[...spareFloor,...spareWheel].map(i=>i.partId)},fitScale:1.1},spareAction([spareCarrier],[{rotation:[0,-Math.PI*2,0],offset:[0,.025,0],to:.35},{offset:[0,.245,0],from:.35}])),
 spareScene([...spareFloor,...spareWheel],{title:"Временное колесо извлекается из ниши",info:"Колесо поднимается целиком после удаления центрального прижима. Видны четыре опоры 64778-16030 и место крепления. Не поднимайте сам автомобиль."},spareAction(spareWheel,[{offset:raiseSpare}])),
 spareScene(spareWheel,{title:"Осмотрите временное запасное колесо и вентиль",info:"Докатка T115/70D14 и диск показаны отдельно. Проверьте состояние реальной шины; холодное давление и ограничения эксплуатации уточняются на табличке и в руководстве именно вашего автомобиля.",fitScale:1.33}),
 spareScene([...spareTools.filter(i=>!i.id.endsWith("/bag")),...spareJack],{title:"Штатный домкрат, рукоятка, ключи и противооткатный упор",info:"Показано содержимое инструментов отдельно от сумки, с условной укладкой. Сверьте реальный набор; домкрат здесь только для узнавания, не используется для подъёма.",direction:[1.15,1.5,-1.35],fitScale:1.13}),
 spareScene(spareAll,{title:"Восстановите штатное крепление в правильной последовательности",info:"Сначала колесо и прижим, затем крышка и её фиксатор. Перед поездкой проверьте, что всё закреплено в штатных местах по руководству. Разнесение условное."},{
  ...spareAction(spareWheel,[{offset:[0,-.28,0],to:.28}]),
  ...spareAction([spareCarrier],[{offset:[-.36,0,0],from:.28,to:.39},{offset:[0,-.245,0],from:.39,to:.52},{offset:[0,-.025,0],rotation:[0,Math.PI*2,0],from:.52,to:.58}]),
  ...spareAction([spareCover],[{offset:[0,-.38,0],from:.58,to:.84}]),
  ...spareAction([spareTopClamp],[{offset:[-.18,0,0],from:.84,to:.91},{offset:[0,-.438,0],from:.91,to:.96},{offset:[0,-.022,0],rotation:[0,Math.PI*2,0],from:.96,to:1}])
 },{
  ...Object.fromEntries(spareWheel.map(i=>[i.id,raiseSpare])),
  [spareCarrier.id]:[.36,.27,0],
  [spareCover.id]:raiseCover,
  [spareTopClamp.id]:[.18,.46,0]
 })
];

// Manual pp. 16–17 distinguishes a second luggage-floor arrangement.
// Use the same original meshes, but never include the separate Type 1 cover
// or its knob in these scenes. This is a local teaching variant, not a
// claim that the mixed canonical catalogue represents both factory packages.
const panelR=spareFind("body-rear-floor-carpet/rear-floor-carpet-board-rh");
const panelL=spareFind("body-rear-floor-carpet/rear-floor-carpet-board-lh");
const luggageCarpet=spareFind("body-rear-floor-carpet/rear-floor-carpet-pile");
const trayR=spareFind("body-rear-floor-box/rear-floor-box-tray-rh");
const trayL=spareFind("body-rear-floor-box/rear-floor-box-tray-lh");
const luggagePanels=[panelR,panelL],luggageTrays=[trayR,trayL];
const variantFloor=[sparePan,spareCross,spareAnchor];
const variantWheel=[...variantFloor,...spareWheel,spareCarrier];
const variantUnderPanels=[...variantWheel,...luggageTrays];
const variantCovered=[...variantUnderPanels,...luggagePanels,luggageCarpet];
const variantTools=[...spareJack,...spareTools.filter(i=>i.id.endsWith("/wheel-wrench"))];
const type2Props=(title,info,assemblyId,extra={})=>({title,info,assemblyId,...extra});
const carpetClear=[0,.40,.76],panelLift=.32,panelAside=.66,trayLift=.30,trayAside=.52;
const separate=(x,y,from=0,to=1)=>[
 {offset:[0,y,0],from,to:from+(to-from)*.55},
 {offset:[x,0,0],from:from+(to-from)*.55,to}
];
const returnFrom=(x,y,from,to)=>[
 {offset:[-x,0,0],from,to:from+(to-from)*.45},
 {offset:[0,-y,0],from:from+(to-from)*.45,to}
];
export const spareAccessPanelScenes=[
 spareScene(variantCovered,type2Props("Тип 2: ковёр над двумя отдельными крышками","Руководство Raum, стр. 16–17: перед снятием запаски типа 2 убираются две крышки и ящик. Здесь при наличии ковра он условно отводится вперёд после подъёма. Круглая крышка типа 1 отсутствует.", "body_rear_floor_carpet",{direction:[.85,1.65,-1.4]}),spareAction([luggageCarpet],[{offset:[0,.40,0],to:.5},{offset:[0,0,.76],from:.5}])),
 spareScene([...variantUnderPanels,...luggagePanels],type2Props("Две жёсткие крышки багажного пола","Обе крышки 58415-46010 и 58416-46010 показываются раздельно. Учебные направления разнесения наружу после подъёма; реальный способ извлечения зависит от обшивки.", "body_rear_floor_carpet",{direction:[.75,1.65,-1.4]}),{
  ...spareAction([panelR],separate(panelAside,panelLift,0,.5)),
  ...spareAction([panelL],separate(-panelAside,panelLift,.5,1))
 }),
 spareScene(variantUnderPanels,type2Props("Извлечение ящика: открыть нишу докатки","На стр. 17 руководство показывает один съёмный ящик. В этой реконструкции для обзора поочерёдно разнесены оба каталожных боковых лотка 59317-46010 и 59318-46010; точная форма, посадка и количество снимаемых вставок по комплектации не подтверждены.", "body_rear_floor_box",{direction:[.75,1.6,-1.4]}),{
  ...spareAction([trayL],separate(-trayAside,trayLift,0,.5)),
  ...spareAction([trayR],separate(trayAside,trayLift,.5,1))
 }),
 spareScene(variantWheel,type2Props("Один центральный прижим запаски","На рисунке типа 2 (стр. 17) после крышек и ящика освобождается только центральный прижим колеса. Использована условная общая модель прижима 51900-18010; точная форма верхней части для типа 2 не подтверждена. Вращение не задаёт усилие или ход резьбы.", "body_floor_spare_well",{localFocus:{part:spareCarrier.partId,node:"integral_two_threaded_ends_and_shank",padding:.04,exclude:[...variantFloor,...spareWheel].map(i=>i.partId)}}),spareAction([spareCarrier],[{rotation:[0,-Math.PI*2,0],offset:[0,.025,0],to:.35},{offset:[0,.245,0],from:.35}])),
 spareScene([...variantFloor,...spareWheel],type2Props("Поднять докатку из освобождённой ниши","Колесо показано целиком после снятия центрального прижима; вертикальный подъём условен. Сам автомобиль не поднимается.", "body_floor_spare_well"),spareAction(spareWheel,[{offset:raiseSpare}])),
 spareScene(spareWheel,type2Props("Осмотреть шину, диск и вентиль","Временная запаска T115/70D14 показана для отдельного осмотра. Размер, давление и допустимая скорость проверяются по реальному колесу и руководству.", "road_wheel_spare",{fitScale:1.33})),
 spareScene(variantTools,type2Props("Домкрат, рукоятка и баллонный ключ","Эти три инструмента указаны на схеме типа 2, стр. 16. Здесь они показываются отдельно, без утверждения о точной посадке. Схема общего автомобиля не изменяется.", "body_standard_tools",{direction:[1.15,1.5,-1.35],fitScale:1.1})),
 spareScene(variantCovered,type2Props("Тип 2: колесо, прижим, ящик, панели и ковёр","Обратный порядок по руководству и условная сборка двух лотков: колесо и его единственный прижим, съёмный ящик, две крышки, затем ковёр при наличии. Инструменты должны быть закреплены отдельно в штатных местах. Не показан фиксатор крышки типа 1.", "body_rear_floor_carpet",{direction:[.75,1.55,-1.4]}),{
  ...spareAction(spareWheel,[{offset:[0,-.28,0],to:.18}]),
  ...spareAction([spareCarrier],[{offset:[-.36,0,0],from:.18,to:.25},{offset:[0,-.245,0],from:.25,to:.35},{offset:[0,-.025,0],rotation:[0,Math.PI*2,0],from:.35,to:.4}]),
  ...spareAction([trayR],returnFrom(trayAside,trayLift,.4,.52)),
  ...spareAction([trayL],returnFrom(-trayAside,trayLift,.52,.64)),
  ...spareAction([panelL],returnFrom(-panelAside,panelLift,.64,.75)),
  ...spareAction([panelR],returnFrom(panelAside,panelLift,.75,.86)),
  ...spareAction([luggageCarpet],[{offset:[0,0,-.76],from:.86,to:.93},{offset:[0,-.40,0],from:.93,to:1}])
 },{
  ...Object.fromEntries(spareWheel.map(i=>[i.id,raiseSpare])),
  [spareCarrier.id]:[.36,.27,0],
  [trayR.id]:[trayAside,trayLift,0],[trayL.id]:[-trayAside,trayLift,0],
  [panelR.id]:[panelAside,panelLift,0],[panelL.id]:[-panelAside,panelLift,0],
  [luggageCarpet.id]:carpetClear
 })
];

const scenesByGuide = {
  ignition: ignitionScenes,
  washer: washerScenes,
  lamp: lampScenes,
  oil: oilScenes,
  filter: airScenes,
  battery: batteryScenes,
  wiper: wiperScenes,
  "rear-wiper": rearWiperScenes,
  "plate-light": plateLightScenes,
  "spare-access": spareAccessScenes,
  "spare-access-panels": spareAccessPanelScenes,
};
export function getStepScene(guideId, n) {
  return scenesByGuide[guideId]?.[n] || null;
}
