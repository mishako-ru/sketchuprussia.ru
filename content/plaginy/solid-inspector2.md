---
title: Solid Inspector² для SketchUp: почему группа не тело
description: Solid Inspector² — бесплатный плагин ThomThom: находит дыры и лишние грани, из-за которых группа не тело. Нужен для 3D-печати и «Вычитания». 2026.
h1: Solid Inspector²: найти и починить дыры в теле SketchUp
updated: 2026-12-03
keywords: solid inspector, solid inspector 2 скачать, солид инспектор, группа не тело sketchup, 3d печать sketchup плагин
sources: https://github.com/thomthom/solid-inspector, https://github.com/thomthom/solid-inspector/releases, https://github.com/thomthom/solid-inspector/commits/main, https://forums.sketchup.com/t/sketchup-2027-struggling-with-wall-creation/351394
kind: plugin
name: Solid Inspector²
author: ThomThom (Thomas Thomassen, Норвегия)
country: NO
summary: Показывает, почему группа или компонент не тело: дыры, внутренние и вывернутые грани, висячие рёбра; многое чинит сам
tasks: 3d-pechat, modelirovanie
license: free
license_note: открытый код, лицензия MIT
price: бесплатно
version: 2.5.1
released: 2022-12-13
su_min: 2014
su2027: unknown
su2027_note: Автор поддержку 2027 не подтверждал. 08.11.2026 плагин советовали на форуме SketchUp в теме про SketchUp 2027, но в какой версии сняты скриншоты, не проверено. TT_Lib² плагину не нужна
os: Windows, macOS
ru_ui: unknown
author_activity: В репозитории 07.05.2026 влиты исправления (#61, #62), 29.05.2026 версия поднята до 2.5.2; ThomThom коммитит в свои проекты и в декабре 2026
status: stale
status_note: Скачать можно только 2.5.1 от 13.12.2022, поэтому не «живой». Но и не заброшен: в репозитории 29.05.2026 версия поднята до 2.5.2 с исправлениями, выпуск пока не опубликован
checked: 2026-12-03
link_github: https://github.com/thomthom/solid-inspector
link_ew: https://extensions.sketchup.com/en/content/solid-inspector%C2%B2
check_github: thomthom/solid-inspector
icon: /img/plaginy/solid-inspector2/icon.png
icon_credit: © Thomas Thomassen, значок из репозитория thomthom/solid-inspector (Media/Icons), лицензия MIT
shot1: /img/plaginy/solid-inspector2/1.webp | Окно Solid Inspector²: ошибки подсвечены в модели, у каждой кнопка Fix | © Thomas Thomassen (ThomThom), блог thomthom.net | https://www.thomthom.net/thoughts/2014/12/solid-inspector%c2%b2-for-sketchup-2014/
shot2: /img/plaginy/solid-inspector2/2.webp | Внутренние грани в модели стакана подсвечены красным | © Thomas Thomassen (ThomThom), блог thomthom.net | https://www.thomthom.net/thoughts/2014/12/solid-inspector%c2%b2-for-sketchup-2014/
shot3: /img/plaginy/solid-inspector2/3.webp | Найдено 103 перевёрнутые грани, они подсвечены на модели | © Thomas Thomassen (ThomThom), блог thomthom.net | https://www.thomthom.net/thoughts/2014/12/solid-inspector%c2%b2-for-sketchup-2014/
shot4: /img/plaginy/solid-inspector2/4.webp | После исправления ошибок нет: группа стала телом, у неё появился объём | © Thomas Thomassen (ThomThom), блог thomthom.net | https://www.thomthom.net/thoughts/2014/12/solid-inspector%c2%b2-for-sketchup-2014/
vid1: wkj5RQn17Vs | Solid Inspector²: поиск и починка ошибок тела | Thomas Thomassen | https://www.youtube.com/@ThomasThomassen
---
**Solid Inspector²** отвечает на вопрос, который SketchUp оставляет без ответа: почему группа не считается телом. Плагин находит дыры, лишние внутренние грани, вывернутые грани и «висячие» рёбра. Он подсвечивает их прямо в модели и многое исправляет сам. Нужен он перед 3D-печатью и перед операциями с телами вроде «Объединения» и «Вычитания». Автор — ThomThom (Томас Томассен), код открыт под лицензией MIT.

## Что умеет

Выделяете группу или компонент, запускаете проверку, и проблемные места загораются в модели. Часть ошибок плагин чинит автоматически. То, что само не исправилось, остаётся подсвеченным, и вы хотя бы знаете, куда смотреть, а не перебираете грани наугад.

## Пример работы

Например, стул. Ножку нужно вычесть из сиденья, а «Вычитание» не срабатывает. Solid Inspector² показывает дыру в торце ножки и лишнюю внутреннюю грань. Обе ошибки он исправляет, ножка становится телом, и «Вычитание» проходит как положено. С моделью для 3D-печати то же самое: слайсер любит замкнутые тела не меньше, чем инструменты SketchUp.

## Ограничения

Последний опубликованный выпуск на GitHub — 2.5.1 от 13 декабря 2022 года. Код при этом живёт. В мае 2026 года автор влил исправления и поднял версию до 2.5.2, но выпуском её пока не оформил. Отсюда красный статус в блоке ниже, хотя плагин не брошен.

По описанию в репозитории нужен SketchUp 2014 или новее, а на Windows — Internet Explorer 9+. Работает на Windows и macOS, TT_Lib² не нужна. Поддержку SketchUp 2027 автор не подтверждал. В ноябре 2026 года плагин советовали на форуме в теме про 2027, но версию SketchUp на скриншотах мы не проверили. Русский интерфейс тоже не проверяли.

## Как установить

Файл `tt_solid_inspector2-2.5.1.rbz` лежит в разделе [Releases на GitHub](https://github.com/thomthom/solid-inspector/releases). Ещё плагин есть в Extension Warehouse, но тот на 3 декабря 2026 года из России отвечает ошибкой 403. Ставится файл через «Расширения → Менеджер расширений → Установить расширение», по шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/). Мусор после импорта перед проверкой удобно убрать бесплатным [CleanUp³](/plaginy/cleanup3/).

А вы проверяете модель перед отправкой на печать или узнаёте о дырах от слайсера?
