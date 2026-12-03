---
title: QuadFace Tools для SketchUp: квады, петли рёбер и UV
description: QuadFace Tools — бесплатный набор ThomThom для квадовой сетки в SketchUp: петли и кольца рёбер, развёртка UV, OBJ с квадами. Версия 1.0.0 от 2025 года.
h1: QuadFace Tools: четырёхугольная сетка в SketchUp
updated: 2026-12-03
keywords: quadface tools, quadface tools скачать, квадфейс, квады в sketchup, развертка uv sketchup, органическое моделирование sketchup
sources: https://github.com/thomthom/quadface-tools, https://github.com/thomthom/quadface-tools/releases/tag/v1.0.0, https://community.sketchucation.com/topic/129714/plugin-quadfacetools, https://community.sketchucation.com/post/1619631, https://github.com/thomthom/tt-library-2
kind: plugin
name: QuadFace Tools
author: ThomThom (Thomas Thomassen, Норвегия)
country: NO
summary: Инструменты для четырёхугольной сетки: петли и кольца рёбер, вставка петель, построение квадов, развёртка UV, OBJ с квадами
tasks: modelirovanie, import-eksport, mebel
license: free
license_note: открытый код, лицензия MIT
price: бесплатно
version: 1.0.0
released: 2025-04-14
su2027: unknown
su2027_note: Плагину нужна TT_Lib². По репозиторию, TT_Lib² 2.16.0 от 07.08.2026 получила сборки под Ruby 3.4, на котором работает SketchUp 2027, но официального подтверждения для самого QuadFace Tools нет
ru_ui: unknown
requires: TT_Lib²
author_activity: Выпуск 1.0.0 оформлен на GitHub 14.04.2025, новых коммитов нет с 22.02.2024; 07.03.2026 участник SketchUcation исправил экспорт OBJ в своём форке и отправил правку автору. Сам ThomThom коммитит в другие проекты в декабре 2026
checked: 2026-12-03
link_github: https://github.com/thomthom/quadface-tools
link_sketchucation: https://community.sketchucation.com/topic/129714/plugin-quadfacetools
link_ew: https://extensions.sketchup.com/en/content/quadface-tools
check_github: thomthom/quadface-tools
check_sketchucation: 129714
shot1: /img/plaginy/quadface-tools/1.webp | Текстура дорожки уложена по квадам: панель QuadFace и меню UV-наложения | © ThomThom, пост автора в теме QuadFaceTools на форуме SketchUcation | https://community.sketchucation.com/post/1288955
shot2: /img/plaginy/quadface-tools/2.webp | Квад-сетка шторы, подсвечены узлы с нестандартным числом рёбер | © ThomThom, пост автора в теме QuadFaceTools на форуме SketchUcation | https://community.sketchucation.com/post/1290511
shot3: /img/plaginy/quadface-tools/3.webp | Соединение рёбер: новые петли рёбер на квад-сетке | © ThomThom, пост автора в теме QuadFaceTools на форуме SketchUcation | https://community.sketchucation.com/post/1276400
shot4: /img/plaginy/quadface-tools/4.webp | Панель QuadFace Tools: выбран инструмент UV-наложения | © ThomThom, пост автора в теме QuadFaceTools на форуме SketchUcation | https://community.sketchucation.com/post/1460704
vid1: HdX517AryWs | QuadFace Tools: UV-наложение | Thomas Thomassen | https://www.youtube.com/@ThomasThomassen
vid2: pcvxdwgWxXM | QuadFace: пример UV-наложения | Thomas Thomassen | https://www.youtube.com/@ThomasThomassen
---
**QuadFace Tools** учит SketchUp работать с четырёхугольной сеткой, квадами. В наборе выделение петель и колец рёбер, вставка и удаление петель, построение квадов, развёртка UV и импорт-экспорт OBJ без потери квадов. Это база органического моделирования в SketchUp: мягкая мебель, предметы, всё, что потом сглаживают в [Artisan 2](/plaginy/artisan2/) или похожих плагинах. Автор — ThomThom (Томас Томассен), код открыт под лицензией MIT.

## Что умеет

Главное — выделение. Плагин берёт всю петлю рёбер вокруг формы или всё кольцо поперёк неё, а не заставляет щёлкать по ребру с зажатой клавишей и тихой руганью. На выделенном кольце можно вставить новую петлю или убрать лишнюю. Для текстур есть развёртка UV, а OBJ плагин читает и пишет так, что квады остаются квадами.

## Пример работы

Например, кресло под сглаживание. Выделяете кольцо рёбер на подлокотнике и вставляете петлю у самого края. После сглаживания подлокотник останется мягким, но у края сохранит чёткую грань. Без такой петли сглаживание скругляет всё подряд, и подлокотник превращается в обмылок.

## Ограничения

Выпуск 1.0.0 оформлен на GitHub в апреле 2025 года, а сам код не менялся с февраля 2024-го. Плагин открытый, так что его подпиливает сообщество: в марте 2026 года участник SketchUcation исправил экспорт OBJ в своём форке и отправил правку автору.

Нужна библиотека TT_Lib² того же автора. По репозиторию видно, что её версия 2.16.0 от 7 августа 2026 года получила сборки под Ruby 3.4. Но официального подтверждения, что сам QuadFace Tools работает в SketchUp 2027, нет. Минимальную версию SketchUp и системы автор в найденных источниках не называет. Русский интерфейс не проверяли.

## Как установить

Файл `TT_QuadFaceTools-1.0.0.rbz` лежит на [странице выпуска на GitHub](https://github.com/thomthom/quadface-tools/releases/tag/v1.0.0). Есть ещё [тема автора на SketchUcation](https://community.sketchucation.com/topic/129714/plugin-quadfacetools) (бесплатная учётная запись) и Extension Warehouse, который на 3 декабря 2026 года из России отвечает ошибкой 403. Сначала ставьте TT_Lib², потом сам плагин через «Расширения → Менеджер расширений → Установить расширение». По шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

Лепите мягкую мебель? Тогда пригодится и [Vertex Tools²](/plaginy/vertex-tools2/): двигать отдельные вершины удобнее там.
