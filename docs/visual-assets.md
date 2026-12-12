# Реестр визуальных ресурсов PULSE 0.5

Дата сверки: 12.12.2026. Стандарт: [Design Guide](../standards/design-guide.md). Область: ветка feature/v0.5-django, отслеживаемые Git файлы. Содержимое серверной media не инвентаризировано.

## Системные ресурсы

| ID | Путь | Назначение | Источник / статус прав |
|---|---|---|---|
| brand-mark | apps/home/static/pulse/brand/mark.svg; src/components/icons/PulseMark.tsx | Фирменный знак | Существующая графика PULSE; авторство подтвердить |
| brand-wordmark | apps/home/static/pulse/brand/wordmark.svg | Логотип публичного меню | Существующая графика PULSE; авторство подтвердить |
| brand-app | public/icon.svg; apps/home/static/pulse/twix-logo.svg | Значок приложения и TWIX | Совпадающие SVG; авторство подтвердить |
| brand-test | public/icon-test.svg | Исторический тестовый значок | Не является утверждённой палитрой DEV |
| section-icons | apps/home/static/pulse/brand/sections.svg | Навигация Django, шесть стабильных symbol ID | Графемы на основе Lucide и POCUS; сверить происхождение отдельных контуров |
| pocus-icon | src/components/icons/PocusIcon.tsx; sections.svg#pocus | Датчик POCUS | Геометрия совпадает; права на исходные референсы не подтверждены |
| lucide-ui | src/components/icons/index.ts | Единый экспорт React | lucide-react ^0.468.0; [upstream LICENSE](https://github.com/lucide-icons/lucide/blob/main/LICENSE); точная установленная версия и notices требуют сверки |
| palette | apps/home/static/pulse/tokens.css | Общие токены React, Django, TWIX | Внутренние значения PULSE |

## Документация и макеты (не ресурсы сайта)

| ID | Путь |
|---|---|
| design-palette | docs/assets/pulse-design-palette.svg |
| design-environments | docs/assets/pulse-interface-environments.svg |
| mock-stories | docs/mockups/issue-11-stories.svg |
| mock-cross-links | docs/mockups/issue-220-cross-links.svg |
| mock-kes | docs/mockups/issue-221-kes.svg |
| mock-self-check | docs/mockups/issue-234-self-check.svg |
| mock-aging | docs/mockups/twix-material-control/aging.svg |
| mock-dashboard | docs/mockups/twix-material-control/dashboard.svg |

Макеты и схемы — проектные материалы репозитория; внешние источники и авторство при наличии проверяются отдельно. Не публиковать как клинические иллюстрации. Для декоративных графем alt не нужен при наличии соседней подписи; для самостоятельного логотипа — название продукта.

## Правила хранения и стабильные идентификаторы

- Django static: системные графемы, логотипы, CSS/JS; не хранить пользовательские загрузки.
- React: локальные компоненты, автономные сборки; не зависеть от внешней сети.
- Django media: изображения Wagtail, баннеры, сторис, аватары. Не переносить существующие записи и файлы без миграции и проверки ссылок.
- Сохранять symbol ID home, clinical_content, calculators, documents, references, pocus; сохранять ID записей CMS.
- Системные знаки и favicon версионируются в Git. Публичный wordmark можно заменить через настройки TWIX; при отсутствии изображения используется системный SVG.
- Для новых ресурсов фиксировать ID, назначение, путь, alt, подпись, автора, источник, лицензию, дату, версию, статус проверки. Не публиковать идентифицирующие данные пациентов.

## CMS: подтверждено кодом

| Возможность | Реализация |
|---|---|
| Медиатека | Wagtail Images/Documents в меню TWIX |
| Иллюстрации статей | FigureBlock: ImageChooserBlock, alt, caption, source, license |
| Баннеры и сторис | Отдельные ImageField, загрузка и валидация через TWIX |
| Коллекции по назначению | Автоматическое создание после migrate; ручная команда sync_media_collections для повторной сверки |
| Метаданные на уровне каждого файла медиатеки | Не подтверждены; у FigureBlock метаданные размещения |
| Управляемые логотипы | BrandSettings: публичный wordmark, штатный fallback; системные знаки остаются static |

## Проверки

- Автоматический тест сверяет геометрию POCUS и фирменного знака в React/Django, совпадение копий значка приложения, стабильные ID спрайта.
- CI проверяет сборку; визуальная проверка после деплоя отдельно.
- Открыто: лицензии, фактическое содержимое media, коллекции, управляемый бренд, проверка всех ссылок и отображения. Не считать инвентаризацию подтверждением прав.

## Единый источник собственных графем

Канонические SVG: brand/sections.svg (POCUS), brand/mark.svg (знак), twix-logo.svg (значок приложения). После изменения выполнить `node scripts/sync-visual-assets.mjs`. React-компоненты и public/icon.svg являются производными для автономной сборки; тест проверяет совпадение геометрии. Стандартные Lucide React и серверный спрайт сохраняют отдельные реализации.

## Базовая проверка совпадений — 12.12.2026

Проверены Git blob SHA всех 14 SVG: единственная группа точных дубликатов — `apps/home/static/pulse/twix-logo.svg` и `public/icon.svg`, намеренная производная копия. Clinical regression checks для ddcbaee успешно завершены, включая проверку геометрии собственных графем. Внешний обратный поиск изображений и проверка прав не проводились; отсутствие внутренних совпадений не доказывает оригинальность. Владелец согласовал отложить подтверждение лицензий до отдельного аудита, не блокировать релиз 0.5. Это не означает наличия разрешения на использование чужих материалов.
