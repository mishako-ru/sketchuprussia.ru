---
title: SketchUp STL: импорт и экспорт STL для 3D-печати
description: SketchUp STL — открытое расширение Trimble для импорта и экспорта STL. Бесплатно, но не обновлялось с 2017 года: STL давно встроен в сам SketchUp.
h1: SketchUp STL: старое расширение для STL и штатный экспорт для 3D-печати
keywords: sketchup stl, stl sketchup плагин, экспорт stl sketchup, импорт stl в sketchup, sketchup для 3d печати, сохранить в stl sketchup
sources: https://github.com/SketchUp/sketchup-stl, https://github.com/SketchUp/sketchup-stl/releases, https://help.sketchup.com/en/sketchup/importing-and-exporting-stl-files-3d-printing, https://forums.sketchup.com/t/317244
kind: plugin
name: SketchUp STL
author: Trimble (SketchUp)
country: US
summary: Импорт и экспорт STL для 3D-печати; сейчас то же самое умеет сам SketchUp, без расширения
tasks: 3d-pechat, import-eksport
license: free
license_note: Открытый код, лицензия MIT
price: бесплатно
version: 2.2.0
released: 2017-12-01
su2027: unknown
su2027_note: Для расширения сведений нет. Сам SketchUp 2027 читает и пишет STL штатно, в заметках к 2027.0 — восстановлена совместимость со старыми STL-файлами
os: Windows, macOS
ru_ui: unknown
author_activity: Последний выпуск 01.12.2017, последний коммит в основную ветку — 04.01.2021; в 2026 году только служебная ветка Renovate (30.06.2026) и новые обращения пользователей (до 08.08.2026). Репозиторий не архивирован
checked: 2026-12-03
link_github: https://github.com/SketchUp/sketchup-stl
link_docs: https://help.sketchup.com/en/sketchup/importing-and-exporting-stl-files-3d-printing
check_github: SketchUp/sketchup-stl
updated: 2026-12-03
cover: video
shot1: /img/plaginy/sketchup-stl/1.webp | Панель «Данные объекта» (в английской версии Entity Info): группа стала телом и показывает объём, такую можно печатать | © Trimble, справка SketchUp «3D-печать модели» | https://help.sketchup.com/en/sketchup/3d-printing-model
vid1: XbEDPekNaik | Правка файлов для 3D-печати в SketchUp | Trimble SketchUp | https://www.youtube.com/@SketchUp
vid2: 3O0PferLWp0 | Моделирование для 3D-печати | Trimble SketchUp | https://www.youtube.com/@SketchUp
---
**SketchUp STL** — расширение, которым Trimble когда-то добавила в SketchUp импорт и экспорт STL, основного формата 3D-печати. Код открыт под лицензией MIT, и для компании это был первый опыт открытого проекта. Сегодня расширение нужно редко. STL давно умеет сам SketchUp, а последний выпуск 2.2.0 вышел 1 декабря 2017 года.

## Что умеет

После установки в меню «Файл» появлялись импорт STL и отдельный пункт экспорта в STL. Больше расширение ничего не делает, и это честно: оно закрывало ровно одну дыру. С 2018 года экспорт STL встроен в SketchUp. Так писал модератор форума Dave R в марте 2025-го. Справка SketchUp про импорт и экспорт STL обновлена 29 сентября 2026 года, а в заметках к SketchUp 2027.0 отдельно сказано, что вернули совместимость со старыми STL-файлами.

## Пример работы

Например, вы нарисовали корпус для датчика и хотите его напечатать. В SketchUp 2025–2027 расширение не нужно: через «Файл → Экспорт» сохраняете 3D-модель в формате STL в миллиметрах и открываете файл в слайсере принтера. Чужую STL-модель, скачанную с сайта, так же штатно открывает «Файл → Импорт».

## Ограничения

С 2017 года выпусков не было, последний коммит в основную ветку сделан в январе 2021-го. В 2026 году в репозитории копошится только служебный бот Renovate, а пользователи всё ещё открывают обращения, последнее в августе. Официально проект не закрыт и не архивирован, поэтому мы называем его заброшенным, а не закрытым. Проверок расширения в SketchUp 2027 никто не публиковал. Есть ли у него русский интерфейс, неизвестно.

## Как установить

Ставить его имеет смысл, только если вы работаете в SketchUp до версии 2018, где штатного STL ещё не было. По README готовый файл .rbz раздаётся через Extension Warehouse, но на 3 декабря 2026 года из России сайт отвечает ошибкой 403. В выпусках на GitHub готового файла нет, только исходный код. Файл .rbz ставится через «Расширения → Менеджер расширений → Установить расширение», по шагам это в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

А вы печатаете прямо из SketchUp или гоняете модель через другие программы?
