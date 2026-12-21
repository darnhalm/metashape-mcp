# Реестр источников и границы проверки

Дата чтения: 21 декабря 2026. Рецепты — самостоятельные краткие инструкции для конкретного MCP, а не копия руководства Agisoft. PDF и фотографии не включены в репозиторий. URL приведены без добавленных меток отслеживания.

| ID | Источник | Проверенные области |
| --- | --- | --- |
| MANUAL | [Agisoft Metashape User Manual, Professional Edition 2.2](https://www.agisoft.com/pdf/metashape-pro_2_2_en.pdf) | Оглавление; Image quality (печатная с. 25), Depth filtering (с. 48, 52), Color calibration (с. 53–54), Aligning chunks (с. 170–171). Это выборочная проверка разделов, не постраничная аттестация всего руководства |
| API | [Metashape Python Reference, Release 2.2.0](https://www.agisoft.com/pdf/metashape_python_api_2_2_0.pdf) | Версия, введение и пример последовательности методов Chunk. Для точных параметров MCP использованы сигнатуры и обработчики REPO; наличие метода API не означает наличие MCP tool |
| MODEL | [3D model reconstruction](https://agisoft.freshdesk.com/support/solutions/articles/31000152092-3d-model-reconstruction) | Add Photos, Align Photos, Build Model, Build Texture, Export Model; статья изменена 08.04.2026 |
| MASKS | [Working with masks](https://agisoft.freshdesk.com/support/solutions/articles/31000153479-working-with-masks) | Полярность, генерация, операции над масками; статья изменена 07.02.2025 |
| AERIAL | [Aerial data processing with GCPs](https://agisoft.freshdesk.com/support/solutions/articles/31000153696-aerial-data-processing-with-gcps-orthomosaic-dem-generation) | Порядок обработки, опорные координаты, точность и калибровка; статья изменена 19.02.2026, содержит возможности начиная с 2.2.1, которые не перенесены автоматически на 2.2.0 |
| GCP | [Control and Check points for aerial surveys](https://agisoft.freshdesk.com/support/solutions/articles/31000154132) | Различие опорных/контрольных точек, точности, проекции, оптимизация; статья изменена 19.02.2026 |
| TARGETS | [Coded targets and Scale bars](https://agisoft.freshdesk.com/support/solutions/articles/31000148855) | Назначение кодированных мишеней и масштаба; статья изменена 07.07.2026; параметры конкретных команд проверены по REPO |
| GROUND | [Point Cloud Classification](https://agisoft.freshdesk.com/support/solutions/articles/31000148866) | Земля, смысл параметров, выбор классов для DTM; статья изменена 15.09.2026 |
| MEASURE | [DEM based measurements](https://agisoft.freshdesk.com/support/solutions/articles/31000148884) | Плановые/пространственные измерения и опорные плоскости объёма; статья изменена 27.03.2026 |
| REPO | [metashape-mcp, фиксированный commit](https://github.com/darnhalm/metashape-mcp/tree/2edb662220060029ca6e16278473122ede18f685) | Сигнатуры metashape_mcp_server.py; workflow_catalog.py; autopilot.py; processing_jobs.py; camera_alignment.py; обработчики start_metashape_mcp.py; model_finishing.py; model_roundtrip.py; tie_point_filtering.py; CONTRIBUTING.md |

Приоритет для запуска: фактическая схема подключённого сервера → подтверждённое поведение его версии → справочник соответствующей версии API. Руководство и KB объясняют назначение этапов, но не расширяют интерфейс сервера.

Правила сравнения до/после, сохранения измерительного оригинала, осторожного выбора порогов и протоколирования непроверенных свойств — проектная методика. Это не универсальные нормативы Agisoft и не стандарты музейной оцифровки.

## Покрытие руководства

| Область | Маршрут библиотеки | Граница |
| --- | --- | --- |
| Установка/активация | README сервера; inspect | Лицензирование и установка Metashape не автоматизируются |
| Съёмка/оборудование | photos, heritage | Проверка входов; планирование полёта и физическая съёмка вне MCP |
| Общий цикл | align, reconstruct, point-cloud, texture, rasters, export | Поддержанные фотограмметрические операции |
| Reference and calibration | markers-scale, reference-crs, calibrate, tie-points | Неизвестные высоты/геоид требуют отдельной проверки |
| Measurements | measure | Нет произвольной плоскости объёма в MCP; выборка DEM не объём |
| Editing | masks, ground, finish-model | Только существующие инструменты и Tasks; ручная векторизация вне этого интерфейса |
| Automation/chunks | chunks, autopilot | Локальные разрешённые задачи; не управление сетевым кластером |
| Мультиспектральность/NDVI | Пока нет проверенного рецепта | Не подменять радиометрическую калибровку CalibrateColors |
| LiDAR/сканы | Импорт доступен в MCP; специальный рецепт не аттестован | Совместную регистрацию и точности проверить на репрезентативных данных |
| Панорамы/4D/спутники/RPC/стерео/анимация | Пока нет проверенных рецептов | Наличие функций в руководстве не означает готовый маршрут в этом MCP |
| ColorChecker и абсолютный цвет | Отдельная будущая методика | Нужны измерения и критерии; штатное выравнивание цвета не заменяет их |

Это первая библиотека для поддержанных основных маршрутов. Один навык с 20 подгружаемыми протоколами позволяет не дублировать общие правила. Расширять её следует по реальным сценариям и подтверждённым возможностям.

## Статус доказательств

- Исходный код и его контракты просмотрены; имена команд проверяются статическим валидатором.
- Справка проверена выборочно по указанным областям; обновляемые KB-статьи не являются неизменяемой документацией 2.2.0.
- Ни один из новых протоколов не прогонялся в живом Metashape в ходе этой работы. Проверки, описанные в прежнем README, не являются автоматической приёмкой новой библиотеки.
- Статическая проверка не доказывает фотограмметрическую точность, корректность данных или наличие всех параметров Tasks в конкретном приложении.
