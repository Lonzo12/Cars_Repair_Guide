# Toyota Raum 2000 — отдельные детали (партия 1)
АвтоГид / Cars_Repair_Guide. Три независимых оригинальных GLB, созданных параметрически в Blender. Можно вращать каждую деталь отдельно и использовать её как объект в 3D-сцене конкретного этапа. В parts.json сохранены стабильные идентификаторы, источники и единицы измерения. Материалы PBR встроены в GLB, внешних текстур не требуется.

| Деталь | Основа | Размеры по каталогу |
|---|---|---|
| Масляный фильтр | MANN-FILTER W 68/3, аналог 90915-10003 | Ø66 × 75 мм; уплотнение Ø55/62 мм |
| Сливная пробка | MASUMA M-49, магнитный аналог | M12×1,25; ключ 14 мм; длина 30,2 мм |
| Уплотнительная шайба | аналог 90430-12031 | Ø12,2/21 × 1,4 мм |

Общий год/двигатель подтверждены предыдущим чатом, GF-EXZ10 пока принято как базовая версия. **Это не заводские CAD-модели.** Номинальные размеры взяты из каталогов производителей аналогов; число отверстий фильтра, форма внутренней части, пропорции отдельных элементов и фактическое исполнение на конкретном автомобиле требуют сверки. Не использовать GLB для изготовления деталей, расчёта зазоров, подбора по резьбе или регулировок при ремонте. Не считать изображения подтверждением допуска к подбору/установке, сверить номер кузова и руководство. Модели подключаются к сценам шагов замены масла; точные положения на автомобиле пока не подтверждены.

## Подключение
В дальнейшем каждая модель должна входить в реестр по стабильному ID, с локальной сценой детали и отдельной трансформацией для расположения на машине. Этап инструкции должен ссылаться на ID детали, точный подузел, ракурс и действие. parts.json содержит три подготовленных учебных сцены без непроверенных значений момента затяжки или выдуманных координат крепления. Сохранить старые инструкции до сверки и миграции.

В Blender: открыть любой GLB через File → Import → glTF 2.0. build_parts.py заново генерирует GLB в public/parts/raum-5efe и изображения в docs/parts, используя Blender 4.x. Редактируемый Blender-файл также существует в самостоятельном архиве первой партии.

## English
First standalone asset batch for the Toyota Raum 2000 / 5E-FE repair guide: a manufacturer-catalogue equivalent spin-on oil filter, magnetic drain plug and separate washer. All meshes are original procedural geometry, with PBR materials and real-world metre units. Fitment, exact factory shape and mounting transforms are unverified; use for visual education only, not as engineering drawings or repair specifications. The app uses separate part scenes; physical mounting transforms remain unverified. See parts.json for dimensions, primary manufacturer references, stable IDs and candidate scene mapping. Open/import GLB files in a glTF viewer or Blender. Source: build_parts.py.

## Партия 2 / Batch 2

Отдельные крышка маслозаливной горловины (12180-55010), прокладка (90430-37140), щуп (15301-11050) и условный локальный участок его направляющей (11452-11041). Номера подтверждены по каталогу EXZ10, но подбор по номеру кузова обязателен. Крышка имеет шесть захватов, полую резьбовую часть, литое обозначение масла; щуп имеет открытое кольцо рукояти и геометрические метки. Размеры второй партии **ориентировочные**, метки некалиброванные, направляющая не отображает всю реальную трассировку. Исходник `build_oil_access.py`, фотографии-референсы и каталоги указаны в `parts.json`.

The second batch contains the filler cap, its separate seal, dipstick and a local hollow teaching section of the dipstick guide. Catalogue part IDs and photographs informed the geometry; exact dimensions, calibration, installed placement and full tube routing are not verified. Run `blender -b --factory-startup --python model/parts/build_oil_access.py` to regenerate these GLBs and JPEG previews. Both batches can be validated with `python model/parts/validate_assets.py` and `blender -b --factory-startup --python model/parts/validate_blender.py`.

## Партия 3 / Batch 3

Поддон 12101-11060 (ориентир: каталог EXZ10 и фотография) создан как полая штампованная деталь с глубокой и мелкой частью, реальными отверстиями фланца и сквозным сливом. Отдельно четыре модели воздушного фильтра: A-1165 (аналог 17801-11050, габариты производителя 180 × 167 × 51 мм), нижняя часть короба 17700-11860/11861 (номер сборки), крышка 17705-11570, условная защёлка (артикул не подтверждён). Короб и крышка полые, впускной и выпускной каналы открыты; складки фильтрующего элемента имеют геометрию. Схема 170800B и источники перечислены в `parts.json`. Два экземпляра защёлки используют один GLB. Геометрия короба, поддона, локальные координаты, резьбы и движения не являются заводскими измерениями.

The third batch includes an open pressed steel sump with deep/shallow chambers and real drain/flange bores; a catalogue-envelope Sakura A-1165 equivalent element with pleated media; a hollow lower air case, upper cap and a spring clip reused as two instances. Housing and sump geometry and clip motion are approximate visual reconstructions from the catalogue diagram and photos, not measured OEM CAD. Generate with `blender -b --factory-startup --python model/parts/build_pan_and_air.py`. The Blender validation additionally ray-tests the drain, flange and air openings, and verifies the filter envelope.

## Партия 4 / Batch 4

Воздушный впуск: патрубок 17880-11231 с полой гофрой и открытым боковым отводом, проволочный винтовой хомут 96111-10690 (два экземпляра), полый впускной воздуховод 17750-11030 и камера резонатора 17894-11120. Внешний вид основан на каталожной схеме 170800B и фотографии хомута; локальная сборка не воспроизводит точную трассировку в моторном отсеке. Размеры и геометрия резьбы ориентировочные.

Аккумулятор: учебный образец GHC-40B19R (187 × 127 × 202 мм корпус, общая высота 227 мм; полярность R). По таблице GS Yuasa штатный тип GF-EXZ10 1998–2002 — 34B19R, для холодного климата — 46B24R; реальная комплектация требует сверки, это не рекомендация замены. Отдельно площадка (74431-14020), прижим (74404-16200), две тяги 74451-16030/16040, гайка 90179-06146 (два экземпляра), плюсовая клемма (90982-05034), условная минусовая клемма и защитный колпачок (отдельные OEM номера не подтверждены). У тяги и гайки есть рельеф резьбы, у клемм отверстия; точные размеры, различия тяг и полный жгут не измерены. Инструкция показывает вертикальное снятие клемм перед отведением, минус первым при снятии и плюс первым при подключении. Не использовать для определения реального момента затяжки, выбора детали либо вместо руководства.

Four intake models (bellows hose with open branch, double-wire screw clamp, hollow inlet and resonator) and nine battery-service models (B19R example, tray, hold-down, two J-rods, repeated nut, positive and negative terminals, insulating boot). Original meshes, openly described visual estimates except the manufacturer's battery envelope; R polarity is checked using the manufacturer's selection diagram. The actual cold-climate variant may differ. Full vehicle routing, measured OEM dimensions and exact wiring are not represented. Rebuild using `blender -b --factory-startup --python model/parts/build_intake_and_battery.py`. The validator checks hollow ducts and bores, the battery envelope and polarity.

## Партия 5 / Batch 5

Передние рамные щётки EXZ10/EXZ15: 550 мм справа (водитель), 450 мм слева (пассажир) и крепление HOOK согласно таблице KIMBLADE. Шарнирная рама, резинка с геометрией рабочего лезвия и пазов, два экземпляра пружинного рельса для каждой щётки, два поводка с открытым J-крюком, адаптер, учебно выделенный язычок, гайка и колпачок поводка — 12 самостоятельных моделей деталей. Локальное стекло с уложенным полотенцем — отдельная **учебная сцена, не деталь автомобиля**. Номера каталога, ссылки на схему 850229 и инструкции по монтажу производителя перечислены в `parts.json`. Размеры рам, рельсов, тяг, пружин, крючка и реального адаптера не измерены; используется условный пример замка J-hook, сверяйте фактическое крепление.

Twelve separate wiper-part meshes: conventional RH/LH compound-link frames, 550/450 mm nominal rubber inserts, backing rails, two open J-hook arms, visual adapter and highlight release tab, mounting nut and protective cover. A thirteenth GLB is the local towel/windshield **educational context**, not a vehicle component. Fitment table establishes nominal blade length and hook type; individual geometry is diagram-based and unmeasured. The hook model demonstrates pivot, release, slide and return while the actual arm must be continuously held. The manufacturer's packaging governs the actual adapter. Rebuild using `blender -b --factory-startup --python model/parts/build_wipers.py`. Validation checks nominal rubber length, hollow J-hook and adapter/nut bores, and cap cavity.

## Партия 6 / Batch 6

Левая фара EXZ10 (ориентир: сборка 81150-46010 и фото детали с Raum 2000) с отдельным полым корпусом и посадочными ушками, прозрачным рассеивателем и двумя отражателями. H4 P43t 12 В 60/55 Вт по таблице Stanley, номинальная длина OSRAM 64193 — 82 мм. Колба, две спирали накаливания, экран, цоколь с тремя выступами и три контакта — одна обслуживаемая лампа, не разборные запчасти. Отдельно открытый чехол 90075-65002, колодка с тремя слотами, индексированная пластина, условная шарнирная пружина. Неверифицированные размеры, форма фиксатора, внутренняя геометрия и короткие отрезки проводов отмечены как учебные; никаких данных распиновки, оптики или заводских зазоров. Проверяйте реальную комплектацию.

Eight original headlamp assets: H4 halogen service assembly, hollow boot, three-slot mechanical connector, local indexed bulb holder and hinge retainer, and photo-based left EXZ10 case, lens and reflectors. The manufacturer envelope length, lamp type and catalogue entries are documented. The glass is translucent to inspect both coils; optical and wiring details are not simulated. Rebuild with `blender -b --factory-startup --python model/parts/build_headlamp.py`. Validation checks 82 mm bulb length and real open passages/slots.

## Партия 7 / Batch 7

Полый двухсекционный бачок EXZ10 85315-46010 по фотографии детали с Raum 2000 и схеме 850498; отдельная крышка, уплотнительная втулка 90068-32002, передний насос 85330-10280 с открытыми входом и выходом; основная магистраль, четыре локальных участка ветвей, тройник, прямой и угловой соединители, открытая двухструйная форсунка (два экземпляра), короткий ремонтный шланг, клипса. Прозрачная жидкость, мягкая щётка, участок стекла и учебные следы струй — четыре контекста, не детали машины. Точные размеры, вместимость, трассировка, внутренняя гидравлика и углы струй не измерялись. Сверяйте реальную комплектацию, регламент и состояние на машине.

Fifteen original visual washer-part GLBs and four independent teaching contexts, using the EXZ10 catalogue and actual reservoir/pump/nozzle images as geometric references. Openings and cavities are real geometry; local pipe lengths, connector shapes and fluid/spray illustrations are not measurements or hydraulic simulation. Rebuild with `blender -b --factory-startup --python model/parts/build_washer.py`. The validator checks open tank, pump, grommet, hose, coupler and nozzle passages.

## Партия 8 / Batch 8

Семь оригинальных моделей: полая клапанная крышка 11201-11030 по фото EXZ10 2001 и каталожной схеме 110510; прокладка 11213-11041, уплотнение свечной трубки 11193-15010, колпачковая гайка 90176-06028, шайба 90210-06013, сквозной резьбовой штуцер 90404-19007 по EPC 150460, внешний датчик давления 83530-28020. Крышка имеет четыре настоящих проходных отверстия, горловину и масляный экран. Размеры, резьбы и раскладка крепежа визуальные оценки, не OEM-допуски. Восемь контекстов (не детали): участок колеса с упорами, местная поверхность посадки фильтра на блоке и сливной пробки, ёмкость, условный слив, воронка, условная заливка, пиктограмма давления. Никакой симуляции давления, объёма масла или прочности опоры.

Seven original vehicle-part models and eight educational service contexts; the hollow cover geometry is based on the EXZ10 catalogue and actual 2001 same-part-number photos, not scanned CAD. The union, seals and pressure switch are visually reconstructed rather than measured. Regenerate with `blender -b --factory-startup --python model/parts/build_oil_completion.py`. Validation additionally tests actual cover, baffle and neck holes, open seals, union, funnel and tray cavity.

## Самостоятельный каталог и хранение / Standalone catalogue and caching

Стабильные ID и метаданные находятся в `parts.json`. `vehicle-registry.js` связывает реальный vehicle ID с манифестом; путь GLB определяется из `asset`, а не из имени машины, жёстко прописанного в просмотрщике. Модели с префиксом `context.` — учебные инструменты и местные пояснения, не автомобильные детали. Для новой модели, не используемой инструкциями, достаточно проверить GLB и внести metadata в манифест; она появится в библиотеке и загрузится по требованию. Для сцены инструкции также зарегистрируйте её ID и добавьте в `service-scenes.js`. По ссылкам каталога можно открыть её независимо. Для другой реальной машины добавьте отдельный манифест и выделенный assetRoot; чужая модель не подставляется автоматически.

`model-assets.js` вычисляет список guide-critical assets из фактически используемых ID. Vite/Workbox предварительно сохраняет их с SHA-256-ревизиями, а остальные модели получают URL с хешем содержимого, кэшируемый только при просмотре или явной загрузке выбранного авто. Снятие дополнительного набора очищает соответствующие URL из отдельного runtime Cache Storage, не базовые инструкции. `test-offline-pack.mjs` проверяет будущее расширение во временном изолированном билде с копией уже существующей модели, не добавляя фиктивный автомобиль или деталь в проект.

The part registry is the authority for stable IDs, paths, source URLs and geometry caveats. New catalogue-only assets need a validated GLB and manifest record; guide-linked assets also require their scene mapping. The small vehicle registry supports actual separate vehicle manifests. The standalone viewer loads a single asset independently of the original car. Workbox precaches only actual current guide model dependencies plus the application shell/original root engine. Optional versioned assets use a runtime cache and can be downloaded and selectively removed. The isolated pack test builds a test-only future asset outside the repository, proving on-demand/offline availability and that guide models survive optional cache deletion.


## Партия 10 / Batch 10 — ignition

Двенадцать дополнительных самостоятельных деталей: свеча Denso K16TR11 (90919-01192) в четырёх экземплярах на моторе, катушки 90919-02226 (1/4) и 90919-02220 (2/3), четыре ВВ провода 90919-15510…15513, фиксатор 19539-11020 (четыре экземпляра), клипсы 90929-01258 / 90464-00561, кронштейн 19968-11030, болт 90119-06595. Denso подтверждает применение и тип свечи; схема EPC 190368B определяет артикулы. Рельеф резьбы, два никелевых боковых электрода, номинальный искровой зазор, керамический изолятор и шайба смоделированы в геометрии. Катушки и провода имеют открытые посадочные гнёзда и ориентировочную форму; длины, различия корпусов, разводка, конструкция контактов и точные точки крепления не проверены. Не утверждается взаимозаменяемость.

Twelve original independent ignition GLBs, visual-only catalogue assets. Regenerate with `blender -b --factory-startup --python model/parts/build_ignition.py`. Geometric checks include spark plug major diameter and side gaps, actual open tower/boot/mount apertures and sanity bounds. Run `node test-ignition-catalog.mjs` against production preview for actual loading, separate views, OEM search, rotation and cached mobile viewing. Subsequent hardware and guide are described below; the complete coil/vehicle assembly remains pending.


## Партия 11 / Batch 11 — ignition fasteners and guide

Четыре отдельные детали крепежа по EPC 190368B: болты 91643-80620 и 91645-80822, двусторонний крепёж 92112-80818 и гайка 90179-08054. Шаг, длины и форма условны, указанные замены по каталогу не проверяются на реальной машине. Два учебных контекста: открытая свечная головка и местный разрез ГБЦ с проходным колодцем. Для регенерации: `blender -b --factory-startup --python model/parts/build_ignition_hardware.py`. Шесть шагов замены свечей используют повторяемые экземпляры и оригинальные модели; не воспроизводят заводскую прокладку проводов и момент. Сервисные рекомендации DENSO: https://am.denso.com/plug-global/basic/torque/.

Four additional bolts/nut with true relief and bore geometry, plus two explanatory contexts. The six-stage spark plug guide is based on the DENSO installation guidance, with the original legacy vehicle and standalone engine preserved. For a new guide without legacy placeholder geometry, the Detail tab returns to its actual stage or, after completion, the engine overview. No claim of fitment or exact thread size for mounting hardware. Browser test: `node test-ignition-guide.mjs`.


## Партия 12 / Batch 12 — starter 0.8 kW and reusable assembly

27 отдельных оригинальных моделей по схеме EPC 190369 (12 В 0,8 кВт, 28100-11150, ранний вариант 2000 г.; центральная опора 28013-70020 до 05.2000), а не модель стартера на глаз как цельный цилиндр. В полом переднем корпусе реально вырезано окно бендикса; открыты фланцы, втулки, внутренний зубчатый венец и отверстия крепежа. Якорь включает визуальные пазы, сегменты коллектора и обмотки. Коллектор, зубья, витки, резьба и внутреннее устройство учебные; не подтверждённые изготовителем размеры и передаточные числа. Вариант 1,0 кВт и оставшиеся мелкие OEM позиции не заявлены готовыми.

`build_starter.py` generates the GLBs; `build_starter_assembly.py` generates the separate `assemblies.json` from visual placement data (metres, local +Y toward drive pinion). This manifest groups 38 named instances referring to the 27 original assets, including repeated planet gears, brushes, springs and through bolts, so individual replacements can be managed by IDs. Its explicit transforms/explode offsets are teaching estimates, not factory geometry or engine bay mounting coordinates. `vehicle-registry.js` validates each reference and vector; the same part loader caches each unique content-versioned GLB, assembles clones and supports isolated instances and group visibility. Assembly assets remain optional, loaded on request; the original seven guides retain the core assets. `test-starter-assembly.mjs` checks reuse, explode, visibility, mobile, and offline after loading.


## Партия 13 / Batch 13 — alternator 70 A

33 оригинальные независимые модели и 52 локальных экземпляра по схеме 190359-B, фото снятого EXZ10 с маркировкой Toyota 27060-11281 DENSO 101211-5970 12V, 70A согласно EPC. Вариант начала 2000 г.: ротор 27330-76030 (по EPC до 07.2000, замена 27330-16390) и крышка 27039-55080 (до 04.2001, замена 27039-70470); различия вариантов не сканировались. Статор, щётка и пружина — физические подкомпоненты, отдельные артикулы для них не присваиваются. Номиналы, размеры подшипников, число шариков, витков и пазов, распиновка и зазоры не считаются доказанными. Генератор моделируется как визуальная конструкция, не как работающая электрическая система.

`blender -b --factory-startup --python model/parts/build_alternator.py` builds original hollow vented frames, cutout rear shield, claw-pole rotor and stator and all subcomponent meshes. `python model/parts/build_alternator_assembly.py` updates only the alternator assembly object in the shared manifest; starter remains intact. Through fastener quantities/roles are based on the figure, not ambiguous automated labels. Browser: `node test-alternator-assembly.mjs`. Test checks 33 unique assets, 52 instances, repeated hardware, isolate/visibility, explode/reassemble, mobile, and offline after on-demand loading.

## Партия 14 / Batch 14 — short block

41 независимая модель по EPC 110414 и 130095-A и руководству Toyota Raum 1997–2003 (номинальные диаметр цилиндра 74 мм, ход 87 мм, коренная шейка 50 мм, шатунная шейка 43 мм; остальные обмеры отсутствуют). Прессовая посадка пальца по руководству, поэтому отдельные стопорные кольца не добавлены. Крышки, половинки вкладышей, кольца и палец разделены на физические компоненты; артикулы комплектов не представляют отдельные номера их составляющих. Размер из каталога не означает подтверждённую ремонтную группу или применимость по VIN. Крепёж и позиции в сборке оценочные. 133 экземпляра, 44 уникальных GLB с ранее созданным поддоном, пробкой и шайбой.

`blender -b --factory-startup --python model/parts/build_shortblock.py` generates the geometry; `python model/parts/build_shortblock_assembly.py` updates the parts registry and short-block assembly without replacing starter/alternator. `node test-shortblock-assembly.mjs` exercises the shared viewer. Exact water jackets, tolerances, bolt specifications, oil pump, head and external mounting are not modeled by this batch.

## Партия 15 / Batch 15 — cylinder head and valve train

35 новых моделей по каталожным схемам EXZ10 Cylinder Head и Camshaft & Valve; наименование и артикулы сверены по ссылкам в parts.json; неподтверждённые индивидуальные номера не присваиваются. Руководство Toyota Raum 1997–2003: номинальные длины клапанов (93,15–93,75 и 93,59–94,19 мм), направляющие (38,5/40,5 мм), свободная пружина 39,8 мм, диаметр толкателя 27,975–27,985 мм, высота кулачков 42,31–42,41 / 41,61–41,71 мм и диаметры шеек. Геометрия каналов, габариты отливки, углы клапанов, профили кулачков и зубьев, порядок/длины креплений, фазы и сопряжения оценочные. 271 экземпляр — 43 уникальных файла с повторно используемыми крышкой, свечами и уплотнениями.

`blender -b --factory-startup --python model/parts/build_cylinderhead.py` generates the original geometry; `python model/parts/build_cylinderhead_assembly.py` updates the head's registry and assembly. `node test-cylinderhead-assembly.mjs` verifies group isolation, individual parts, exploded state, responsive canvas and offline loading.
