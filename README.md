# АвтоГид · Cars Repair Guide

[English](#english)

Мобильное веб-приложение помогает выбрать работу, найти нужный узел на вращаемой 3D-схеме и пройти инструкцию шаг за шагом. В первой версии доступна **Toyota Raum 2000 года, двигатель 5E, 1 496 см³**. Интерфейс и инструкции на русском языке.

## Двигатель 5E-FE

На карточке Toyota Raum нажмите **«Двигатель 3D»**. Прямая ссылка внутри приложения — `/#engine`. На этом экране виден только снятый двигатель. Вращайте модель одним пальцем, меняйте масштаб двумя. Выберите «Выпуск», «Ремень», «Впуск» или «Сверху». Круговая стрелка возвращает общий вид. Ссылка «К автомобилю» открывает каталог.

<img src="docs/engine.png" width="300" alt="Двигатель 5E-FE без кузова, общий вид">

[Файл 5e-fe.glb](public/5e-fe.glb) содержит внешнюю геометрию двигателя, материалы и рассчитанное затенение. Для просмотра нужен загрузчик с поддержкой EXT_meshopt_compression и KHR_mesh_quantization. Студийный свет и фактура поверхности добавляются в приложении. На экране руководства «Мотор» по-прежнему показывает компоновку под капотом.

Форму восстанавливал по [фотографиям Raum](https://www.carsensor.net/usedcar/detail/AU7640727695/index.html), [снимкам 5E-FE](https://otoba.ru/dvigatel/toyota/5e-fe.html) и [виду со стороны выпуска](https://commons.wikimedia.org/wiki/File:Toyota_5E-FE_engine.jpg). На фотографиях разные исполнения. Расположение креплений, ремней и проводки ориентировочное. Модель не предназначена для измерений, прокладки ремней и проверки совместимости деталей.

## Как пользоваться

1. Нажмите кнопку выбора на карточке автомобиля и выберите Toyota Raum. Пока это единственный автомобиль в каталоге.
2. Найдите работу через поиск или категории. Доступны замена моторного масла с фильтром, воздушного фильтра, аккумулятора, передних щёток, галогенной лампы фары и ремонт омывателя. Значок закладки добавляет работу в «Избранное».
3. Откройте руководство. Вращайте модель одним пальцем, меняйте масштаб двумя пальцами или кнопками + и −. Круговая стрелка возвращает исходный ракурс. «Внутри» скрывает кузов, «Салон» открывает вид на приборную панель, а «Мотор» поднимает капот. В режиме «Внутри» оранжевая подсветка указывает на узел из текущего руководства. Выберите «Деталь», чтобы рассмотреть его отдельно в исходных цветах.
4. Прочитайте раздел «Что понадобится» и все шаги до начала работ. Переключайтесь между шагами стрелками. После последнего шага нажмите «Завершить». Закладки и текущий шаг каждой работы хранятся в браузере на этом устройстве. Очистка данных сайта удалит их.

| Выбор работы | Осмотр кузова | Внутренние узлы | Шаг инструкции |
| --- | --- | --- | --- |
| ![Каталог](docs/catalog.png) | ![Кузов](docs/model.png) | ![Внутри](docs/inside.png) | ![Шаги](docs/steps.png) |

### Геометрия Toyota Raum

За основу взята [Toyota Raum Separate GF-EXZ10](https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/) с передним приводом и двигателем 5E-FE из каталога Toyota за август 1999 года. Размеры кузова без зеркал составляют 4045 × 1685 × 1535 мм, база 2520 мм, колея 1400 мм спереди и 1395 мм сзади. В сцене одна единица равна метру. У [полноприводной GF-EXZ15](https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006091/) высота и колея отличаются. Проверьте код на табличке автомобиля.

Кузов и салон построены по фотографиям из каталога и [видам спереди](https://commons.wikimedia.org/wiki/File:Z10_Toyota_Raum_1.jpg) и [сзади](https://commons.wikimedia.org/wiki/File:Z10_Toyota_Raum_2.jpg). Для компоновки двигателя 5E, панели приборов, сидений и дверей использованы [фотографии Toyota Raum 1.5 Separate C Package 2000 года](https://www.carsensor.net/usedcar/detail/AU7640727695/index.html). Геометрия и шкалы приборов созданы программно. Показания приборов иллюстративные. Форма поверхностей, салон и моторный отсек восстановлены приближённо. Не используйте модель для измерения зазоров и подбора деталей.

<img src="docs/cabin.png" width="260" alt="Вид на праворульную панель"> <img src="docs/motor.png" width="260" alt="Вид под капотом Toyota Raum">

**Безопасность.** Изображение автомобиля создано для иллюстрации. 3D-модель упрощена, расположение узлов условное. Инструкции справочные, время приблизительное. Проверьте применимость процедуры, номера деталей, допуски, объёмы и моменты затяжки по номеру кузова и заводской документации. Если есть расхождения или нет подходящего оборудования, обратитесь в сервис.

## Установка на телефон

Откройте опубликованную HTTPS-версию. На Android в Chrome выберите «Установить приложение» или «Добавить на главный экран». На iPhone откройте Safari → «Поделиться» → «На экран Домой». После первой полной загрузки и сохранения файлов браузером приложение доступно без сети. Для 3D нужен WebGL 2.

## English

**Cars Repair Guide** is a mobile web app for choosing a maintenance task, exploring a rotatable 3D diagram and following step-by-step instructions. The first supported car is the **2000 Toyota Raum, 5E engine, 1,496 cc**. The app and guides are in Russian.

### Standalone 5E-FE engine

Tap **Двигатель 3D** on the Toyota Raum banner or open `/#engine`. Drag to rotate and pinch to zoom. The presets show the overall assembly, exhaust, belt drive, intake and top. Use the circular arrow to reset and «К автомобилю» to return to the catalog. The guide’s «Мотор» tab still shows the engine in the car.

<img src="docs/engine.png" width="300" alt="Standalone 5E-FE engine">

[5e-fe.glb](public/5e-fe.glb) includes the exterior geometry, materials and baked vertex shading. Viewers need EXT_meshopt_compression and KHR_mesh_quantization. The app adds studio lighting and surface grain. References include [the Raum photo series](https://www.carsensor.net/usedcar/detail/AU7640727695/index.html), [5E-FE photos](https://otoba.ru/dvigatel/toyota/5e-fe.html) and [an exhaust-side view](https://commons.wikimedia.org/wiki/File:Toyota_5E-FE_engine.jpg). Variants differ. Do not use this visual reconstruction for measurements, belt routing or parts fitment.

### How to use

1. Tap the vehicle selector on the banner and choose the Toyota Raum, currently the only car.
2. Search or filter by category. The six guides cover engine oil and oil filter, engine air filter, battery, front wiper blades, halogen headlight bulb and windshield washer repair. Tap the bookmark to save a guide under «Избранное».
3. Open a guide. Drag to rotate, pinch or use + and − to zoom, and tap the circular arrow to reset. Select «Внутри» to hide the body, «Салон» for the dashboard or «Мотор» to raise the bonnet. In the cutaway view, orange highlights the assembly for the selected guide. Tap «Деталь» to isolate it in its original colors.
4. Review the supplies and all steps before starting. Use the arrows to navigate and «Завершить» to finish. Bookmarks and progress for each guide are saved in this browser until site data is cleared.

| Catalog | Exterior | Internal components | Instructions |
| --- | --- | --- | --- |
| ![Catalog](docs/catalog.png) | ![Exterior](docs/model.png) | ![Inside](docs/inside.png) | ![Steps](docs/steps.png) |

### Model reference

The [August 1999 Toyota catalog entry for the front-wheel-drive GF-EXZ10 Separate](https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/) supplies the dimensions of the 5E-FE model. The body measures 4045 × 1685 × 1535 mm excluding mirrors, with a 2520 mm wheelbase and 1400/1395 mm front/rear tracks. One scene unit represents one metre. The [4WD GF-EXZ15](https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006091/) differs in height and track. Check your vehicle plate. The [2000 Toyota Raum 1.5 Separate C Package photo series](https://www.carsensor.net/usedcar/detail/AU7640727695/index.html) informed the engine layout, dashboard, seating and door panels. Geometry and dial graphics are generated in code. Gauge readings are illustrative. Exterior contours, interior and engine bay are approximate. Do not measure clearances or infer part fitment from the model.

<img src="docs/cabin.png" width="260" alt="Right-hand-drive dashboard"> <img src="docs/motor.png" width="260" alt="Toyota Raum engine compartment">

**Safety.** The vehicle image is illustrative. The 3D model uses approximate geometry and component locations. Guides are general references and times are estimates. Check the frame number and factory manual for applicability, parts, fluid specifications, capacities and torque values. If the vehicle differs or you lack the equipment, consult a qualified technician.

### Phone installation

Open the deployed HTTPS site. In Chrome on Android, choose Install app or Add to Home screen. In Safari on iPhone, select Share → Add to Home Screen. Offline use requires a completed initial load and browser caching. The viewer needs WebGL 2.

## Локальный запуск / Local development

Node.js 22.12+ · npm · Chromium

```sh
npm ci
npm run dev
```

Файл GLB уже включён в репозиторий. После изменения геометрии в `model/` выполните `npm run model` перед сборкой. В исходниках размеры заданы в миллиметрах, при экспорте переводятся в метры.

The GLB is checked in. Run `npm run model` before building if you change the geometry in `model/`. The generator uses millimetres and exports metres.

Сборка и проверка / Production build and preview

```sh
npm run build
npm run preview
```

В другом терминале запустите тесты при работающем сервере на порту 4173. Для обновления снимков добавьте DOCS=1. По умолчанию используется /usr/bin/chromium.

Run tests in a second terminal while the preview is running on port 4173. Set DOCS=1 to refresh screenshots. Override the default Chromium path if needed.

```sh
CHROMIUM_PATH=/usr/bin/chromium npm test
```

Разместите содержимое каталога `dist/` в корне HTTPS-сайта. Для установки и автономного режима используйте сборку, а не сервер разработки.

Serve the contents of `dist/` at the root of an HTTPS site. Use the production build for installation and offline support.

## Поэтапные 3D-детали / Step-specific 3D parts

Для «Замена моторного масла» доступны семь оригинальных GLB: фильтр, сливная пробка, шайба, крышка горловины, её уплотнение, щуп и локальный участок направляющей. На этапах доступа, слива, установки, заливки/проверки уровня и проверки герметичности открываются соответствующие сцены, любую деталь можно осмотреть отдельно. «Показать движение» и ползунок позволяют увидеть и повторить движение пробки относительно шайбы и извлечение/возвращение щупа. Оригинальные виды автомобиля и отдельная модель 5E-FE сохранены. Геометрия первой партии основана на каталогах аналогов, второй — на номерах деталей и фотографиях. Точные размеры крышки и щупа, калибровка меток, форма поддона, трассировка направляющей и расположение деталей на автомобиле остаются непроверенными. Не использовать 3D-модели для подбора деталей, изготовления или вместо заводской документации.

Seven original GLBs for the oil service: filter, drain plug, washer, filler cap, gasket, dipstick and a local section of the dipstick guide. Access, drain, installation, fill/level and inspection steps switch to related scenes; users can isolate each part. The motion button and slider demonstrate plug movement relative to its washer and dipstick withdrawal/reinsertion. Original vehicle views and the standalone 5E-FE engine are retained. Initial parts use manufacturer catalogue equivalents; the access parts are photo-based visual estimates. Actual dimensions, dipstick calibration, pan shape, guide routing and installed locations remain unverified. These are educational visuals, not repair specifications or factory CAD.

![Oil-service parts](docs/parts/01-overview.png)
![Filter mounting face](docs/parts/02-filter-base.png)

Asset references and reproducible modeling script: [model/parts](model/parts/README.md); stable IDs and scene descriptions: [service-scenes.js](service-scenes.js).

![Drain plug and washer in mobile step viewer](docs/parts-stage-drain.png)
![Individual filter in mobile step viewer](docs/parts-stage-filter.png)

<img src="docs/parts/04-oil-cap.jpg" width="260" alt="Oil filler cap and gasket"> <img src="docs/parts/05-oil-cap-underside.jpg" width="260" alt="Threaded filler cap underside">

<img src="docs/parts/08-dipstick-grip.jpg" width="200" alt="Open yellow dipstick grip"> <img src="docs/parts/07-dipstick-tip.jpg" width="200" alt="Illustrative dipstick indicator marks">

![Filler cap in step viewer](docs/parts-stage-cap.png)
![Dipstick withdrawal in step viewer](docs/parts-stage-dipstick.png)
![Illustrative marks in close-up](docs/parts-stage-marks.png)

Проверка новых сцен / New scene test: start the production preview at port 4173 and run npm run test:parts. The test covers step transitions, separate part selection, action playback and slider, offline PWA reload, original car Detail view, and responsive widths.
