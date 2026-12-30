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
