# АвтоГид · Cars Repair Guide

[English](#english)

Мобильное веб-приложение помогает выбрать работу, найти нужный узел на вращаемой 3D-схеме и пройти инструкцию шаг за шагом. В первой версии доступна **Toyota Raum 2000 года, двигатель 5E, 1 496 см³**. Интерфейс и инструкции на русском языке.

## Как пользоваться

1. Нажмите кнопку выбора на карточке автомобиля и выберите Toyota Raum. Пока это единственный автомобиль в каталоге.
2. Найдите работу через поиск или категории. Доступны замена моторного масла с фильтром, воздушного фильтра, аккумулятора, передних щёток, галогенной лампы фары и ремонт омывателя. Значок закладки добавляет работу в «Избранное».
3. Откройте руководство. Вращайте модель одним пальцем, меняйте масштаб двумя пальцами или кнопками + и −. Круговая стрелка возвращает исходный ракурс. «Внутри» скрывает кузов, «Деталь» показывает выделенный узел отдельно.
4. Прочитайте раздел «Что понадобится» и все шаги до начала работ. Переключайтесь между шагами стрелками. После последнего шага нажмите «Завершить». Закладки и текущий шаг каждой работы хранятся в браузере на этом устройстве. Очистка данных сайта удалит их.

| Выбор работы | Осмотр кузова | Внутренние узлы | Шаг инструкции |
| --- | --- | --- | --- |
| ![Каталог](docs/catalog.png) | ![Кузов](docs/model.png) | ![Внутри](docs/inside.png) | ![Шаги](docs/steps.png) |

**Безопасность.** Изображение автомобиля создано для иллюстрации. 3D-модель упрощена, расположение узлов условное. Инструкции справочные, время приблизительное. Проверьте применимость процедуры, номера деталей, допуски, объёмы и моменты затяжки по номеру кузова и заводской документации. Если есть расхождения или нет подходящего оборудования, обратитесь в сервис.

## Установка на телефон

Откройте опубликованную HTTPS-версию. На Android в Chrome выберите «Установить приложение» или «Добавить на главный экран». На iPhone откройте Safari → «Поделиться» → «На экран Домой». После первой полной загрузки и сохранения файлов браузером приложение доступно без сети. Для 3D нужен WebGL 2.

## English

**Cars Repair Guide** is a mobile web app for choosing a maintenance task, exploring a rotatable 3D diagram and following step-by-step instructions. The first supported car is the **2000 Toyota Raum, 5E engine, 1,496 cc**. The app and guides are in Russian.

### How to use

1. Tap the vehicle selector on the banner and choose the Toyota Raum, currently the only car.
2. Search or filter by category. The six guides cover engine oil and oil filter, engine air filter, battery, front wiper blades, halogen headlight bulb and windshield washer repair. Tap the bookmark to save a guide under «Избранное».
3. Open a guide. Drag to rotate, pinch or use + and − to zoom, and tap the circular arrow to reset. Select «Внутри» to hide the body or «Деталь» to isolate the highlighted component.
4. Review the supplies and all steps before starting. Use the arrows to navigate and «Завершить» to finish. Bookmarks and progress for each guide are saved in this browser until site data is cleared.

| Catalog | Exterior | Internal components | Instructions |
| --- | --- | --- | --- |
| ![Catalog](docs/catalog.png) | ![Exterior](docs/model.png) | ![Inside](docs/inside.png) | ![Steps](docs/steps.png) |

**Safety.** The vehicle image is illustrative. The 3D model uses approximate geometry and component locations. Guides are general references and times are estimates. Check the frame number and factory manual for applicability, parts, fluid specifications, capacities and torque values. If the vehicle differs or you lack the equipment, consult a qualified technician.

### Phone installation

Open the deployed HTTPS site. In Chrome on Android, choose Install app or Add to Home screen. In Safari on iPhone, select Share → Add to Home Screen. Offline use requires a completed initial load and browser caching. The viewer needs WebGL 2.

## Локальный запуск / Local development

Node.js 22.12+ · npm · Chromium

```sh
npm ci
npm run dev
```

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
