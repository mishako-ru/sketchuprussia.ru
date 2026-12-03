---
title: Ruby Console+ для SketchUp: консоль Ruby с редактором
description: Ruby Console+ — бесплатная консоль Ruby для SketchUp: подсветка, автодополнение, редактор файлов. Последний выпуск 2024 года, в SketchUp 2027 не проверена.
h1: Ruby Console+: консоль Ruby для тех, кто пишет скрипты в SketchUp
kind: plugin
name: Ruby Console+
author: Aerilius
summary: Улучшенная консоль Ruby и мини-IDE для SketchUp: подсветка синтаксиса, автодополнение, история, редактор файлов, выбор объекта в модели указателем
tasks: avtomatizaciya
license: free
license_note: Открытый код, лицензия MIT
price: бесплатно
version: 3.2.0
released: 2024-12-04
su_min: 2014
su2027: unknown
su2027_note: Автор о SketchUp 2027 не писал, отчётов о работе в 2027 нет. В коде плагина есть проверка JSON::VERSION_MAJOR, из-за которой он не загружается при библиотеке json 2.7.3 и новее (issue #46 от 04.12.2025, без ответа). В SketchUp 2027 встроен Ruby 3.4; если с ним идёт json 2.7.3 или новее, сбой вероятен. Это вывод по коду, на практике не проверено
os: Windows, macOS
ru_ui: unknown
author_activity: Последние изменения Aerilius в репозитории — 04–05.12.2024; issue #46 (04.12.2025) без ответа, публичной активности в 2025–2026 годах не нашли
checked: 2026-12-03
link_github: https://github.com/Aerilius/sketchup-console-plus
link_sketchucation: https://sketchucation.com/plugin/812-ae_console
check_github: Aerilius/sketchup-console-plus
check_sketchucation: 136020
keywords: ruby console plus, ruby console+ для sketchup скачать, консоль ruby sketchup, руби консоль скетчап, редактор ruby для sketchup
sources: https://github.com/Aerilius/sketchup-console-plus, https://github.com/Aerilius/sketchup-console-plus/tags, https://github.com/Aerilius/sketchup-console-plus/issues/46, https://community.sketchucation.com/topic/136020, https://help.sketchup.com/en/release-notes/sketchup-desktop-20270
updated: 2026-12-03
shot1: /img/plaginy/ruby-console-plus/console.png | Консоль: строка кода и её результат идут парами | © Andreas Eisenbarth (Aerilius), папка screenshots репозитория sketchup-console-plus, лицензия MIT | https://github.com/Aerilius/sketchup-console-plus/tree/master/screenshots
shot2: /img/plaginy/ruby-console-plus/editor.png | Встроенный редактор для длинных скриптов | © Andreas Eisenbarth (Aerilius), папка screenshots репозитория sketchup-console-plus, лицензия MIT | https://github.com/Aerilius/sketchup-console-plus/tree/master/screenshots
---
**Ruby Console+** — бесплатная замена стандартной консоли Ruby в SketchUp от разработчика Aerilius. По сути маленькая среда разработки: подсветка синтаксиса, автодополнение, история команд и редактор файлов. Код открыт под лицензией MIT. Пригодится тем, кто пишет скрипты и собственные плагины.

## Что умеет

Кроме подсветки и автодополнения, в плагине есть встроенный редактор файлов, так что скрипт можно править, не выходя из SketchUp. Объект модели выбирают указателем и сразу получают на него ссылку в консоли. В трассировке ошибок имена файлов становятся ссылками: искать, где упало, вручную не придётся.

## Пример работы

Например, в модели кухни нужно перекрасить все грани внутри группы фасада в новый материал. Выбираете группу указателем Ruby Console+, получаете на неё ссылку в консоли и одной строкой Ruby проходите по граням, назначая материал. С чего начать писать такие строки, рассказано в статье [Консоль Ruby в SketchUp](/avtomatizaciya/ruby-console/).

## Ограничения

Последняя версия 3.2.0 вышла 4 декабря 2024 года, с тех пор изменений в репозитории нет. В SketchUp 2027 появилась штатная консоль Ruby, которую можно закрепить в интерфейсе на Windows и Mac. Для простых задач её может хватить.

Поддержка SketchUp 2027 не подтверждена, и есть риск посерьёзнее. В коде плагина стоит проверка версии библиотеки json. В [issue #46](https://github.com/Aerilius/sketchup-console-plus/issues/46) от 4 декабря 2025 года пользователь сообщил, что при json 2.7.3 и новее плагин падает с ошибкой NameError и не загружается. Ответа автора нет. В SketchUp 2027 встроен Ruby 3.4, и если с ним идёт такая версия json, сбой вероятен. Это наш вывод по коду, отчётов из SketchUp 2027 пока нет. Русский интерфейс автор не заявляет.

## Как установить

Скачайте .rbz с [GitHub автора](https://github.com/Aerilius/sketchup-console-plus) или из [PluginStore на SketchUcation](https://sketchucation.com/plugin/812-ae_console), для него нужна бесплатная учётная запись. Дальше «Расширения → Менеджер расширений → Установить расширение», подробно по шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/). Заголовок темы на SketchUcation устарел и называет версию 3.0.2 2017 года, так что ориентируйтесь на GitHub.

Поставили в SketchUp 2027? Напишите нам, загрузилась консоль или нет, и мы поправим карточку.
