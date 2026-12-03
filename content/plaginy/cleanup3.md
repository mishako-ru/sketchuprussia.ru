---
title: CleanUp³ для SketchUp: чистка модели одной командой
description: CleanUp³ от ThomThom — бесплатный плагин для SketchUp: убирает мусорную геометрию, сливает лишние грани, чистит модель после DWG. Статус на 2026.
h1: CleanUp³: бесплатная чистка модели SketchUp от мусора
updated: 2026-12-03
keywords: cleanup sketchup, cleanup3 скачать, клинап, очистка модели sketchup плагин, удалить лишние линии sketchup, tt_lib2
sources: https://github.com/thomthom/cleanup, https://github.com/thomthom/cleanup/tags, https://community.sketchucation.com/topic/115559/plugin-cleanup, https://github.com/thomthom/tt-library-2, https://forums.sketchup.com/t/were-can-i-find-the-cleanup3-add-on-for-older-versions-sketchup-pro-2019/337911
kind: plugin
name: CleanUp³
author: ThomThom (Thomas Thomassen, Норвегия)
country: NO
summary: Чистит модель: удаляет лишнюю, скрытую и дублирующуюся геометрию, сливает копланарные грани и одинаковые материалы
tasks: modelirovanie, import-eksport, avtomatizaciya
license: free
license_note: открытый код, лицензия MIT
price: бесплатно
version: 3.4.6
released: 2024-02-24
su2027: unknown
su2027_note: Плагину нужна TT_Lib². По репозиторию, TT_Lib² 2.16.0 от 07.08.2026 получила сборки под Ruby 3.4, на котором работает SketchUp 2027, но официального подтверждения для самого CleanUp³ нет
ru_ui: unknown
requires: TT_Lib²
author_activity: ThomThom активен: коммиты на GitHub 02.12.2026 (True Bend); по CleanUp³ последний раз отвечал на форуме SketchUp 12.08.2025
status_note: Версия 3.4.6 — по тегу в репозитории (24.02.2024); в разделе Releases на GitHub последняя сборка старее — 3.4.3 от 2019 года
checked: 2026-12-03
link_github: https://github.com/thomthom/cleanup
link_sketchucation: https://community.sketchucation.com/topic/115559/plugin-cleanup
link_ew: https://extensions.sketchup.com/en/content/cleanup%C2%B3
check_github: thomthom/cleanup
check_sketchucation: 115559
shot1: /img/plaginy/cleanup3/1.webp | До и после очистки: в «Информации о модели» меньше рёбер, граней, материалов | © ThomThom, первый пост темы CleanUp на форуме SketchUcation | https://community.sketchucation.com/topic/115559/plugin-cleanup
shot2: /img/plaginy/cleanup3/2.webp | Окно CleanUp³: скрытая геометрия, дубли граней, слои, материалы, рёбра | © ThomThom, пост автора в теме CleanUp на форуме SketchUcation | https://community.sketchucation.com/post/1303199
shot3: /img/plaginy/cleanup3/3.webp | Меню CleanUp³: очистка с последними настройками и отдельные операции | © ThomThom, первый пост темы CleanUp на форуме SketchUcation | https://community.sketchucation.com/topic/115559/plugin-cleanup
vid1: seJYub0LCmQ | CleanUp³: очистка модели | Thomas Thomassen | https://www.youtube.com/@ThomasThomassen
---
**CleanUp³** чистит модель SketchUp одной командой. Он удаляет неиспользуемое, скрытую и дублирующуюся геометрию, одиночные рёбра. Сливает копланарные грани и одинаковые материалы, чинит разбитые рёбра и переносит рёбра и грани на тег по умолчанию (Untagged, в старых версиях Layer0). Автор — ThomThom (Томас Томассен), код открыт под лицензией MIT.

## Что умеет

Больше всего плагин выручает после импорта. Чужой файл или модель из DWG приходит с треугольниками на плоских гранях, обрывками рёбер и пятью одинаковыми материалами. Встроенная очистка SketchUp («Сведения о модели → Статистика») уберёт только неиспользуемые компоненты и материалы. А этот плагин разбирается с самой геометрией.

## Пример работы

Например, кухня, импортированная из DWG. На столешнице и фасадах вместо ровных граней сетка из треугольников, по углам торчат одиночные рёбра. Плагин сливает лишние треугольники на плоских гранях и удаляет одиночные рёбра. Модель становится легче. А фасад теперь выделяется одним щелчком, а не по кусочкам.

## Ограничения

Последняя версия, 3.4.6, датирована февралём 2024 года (по тегу в репозитории). Сам ThomThom при этом работает, но над другими проектами. Минимальная версия SketchUp в источниках расходится: от 7.1 в старом посте до «работает и в 2019» у автора в 2025 году.

Нужна библиотека TT_Lib² того же автора. Её версия 2.16.0 от 7 августа 2026 года получила сборки под Ruby 3.4, на котором работает SketchUp 2027. Но совместимость самого CleanUp³ с 2027 автор официально не подтверждал. Русский ли интерфейс, мы не проверяли.

Перед чисткой большой модели сохраните копию файла. Так спокойнее.

## Как установить

Сначала поставьте TT_Lib² ([исходники на GitHub](https://github.com/thomthom/tt-library-2)), потом сам плагин. На [GitHub плагина](https://github.com/thomthom/cleanup) в разделе Releases лежит только сборка 3.4.3. Ещё есть [тема автора на SketchUcation](https://community.sketchucation.com/topic/115559/plugin-cleanup) (нужна бесплатная учётная запись) и Extension Warehouse, который на 3 декабря 2026 года из России отвечает ошибкой 403. Файл .rbz ставится через «Расширения → Менеджер расширений → Установить расширение», по шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

Если после чистки модель всё равно не считается телом, загляните в [Solid Inspector²](/plaginy/solid-inspector2/) того же автора. А сколько треугольников обычно на вашей столешнице после DWG, признавайтесь?
