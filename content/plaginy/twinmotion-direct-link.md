---
title: Twinmotion для SketchUp: Direct Link и Datasmith
description: Бесплатный плагин Epic Games передаёт модель SketchUp в Twinmotion: Direct Link и экспорт Datasmith. Официально до SketchUp 2026, о 2027 пока ничего.
h1: Twinmotion Direct Link и Datasmith Exporter для SketchUp
kind: plugin
name: Twinmotion Direct Link / Datasmith Exporter
author: Epic Games
country: US
summary: Передаёт модель SketchUp в Twinmotion: Direct Link с синхронизацией геометрии, материалов и камеры и экспорт в файл .udatasmith
tasks: render, import-eksport, arhitektura
license: free
license_note: Плагин бесплатный (по поисковой выдаче официальной страницы); условия самой Twinmotion мы не проверяли
version: Datasmith Exporter 5.7.200
released: 2026-04-14
su_min: 2019
su_max: 2026
su2027: unknown
su2027_note: Документация Epic называет для Direct Link и Auto Sync SketchUp Pro 2020–2026; о SketchUp 2027 нет ни в документации, ни в заметках к Twinmotion 2026.2 Preview
os: Windows, macOS
requires: Twinmotion (по странице плагина — версии 2023.1–2026.1)
author_activity: Epic выпустила Twinmotion 2026.1 (апрель 2026) и предварительную 2026.2 Preview, где исправлены ошибки Direct Link для SketchUp
checked: 2026-12-03
link_site: https://www.twinmotion.com/plugins/sketchup-pro
link_docs: https://dev.epicgames.com/documentation/twinmotion/supported-design-applications-for-datasmith
link_ew: https://extensions.sketchup.com/extension/14f772b6-5fdc-45df-9d39-27d25f5ecba5/datasmith-exporter-for-twinmotion-and-unreal-engine
keywords: twinmotion для sketchup, twinmotion direct link sketchup, datasmith exporter sketchup, твинмоушн, перенести модель sketchup в twinmotion
sources: https://www.twinmotion.com/plugins/sketchup-pro, https://dev.epicgames.com/documentation/twinmotion/supported-design-applications-for-datasmith, https://forums.unrealengine.com/t/epic-is-stopping-commerce-with-russia-in-our-games-what-does-this-mean-exactly/504428
updated: 2026-12-03
shot1: /img/plaginy/twinmotion-direct-link/1.webp | Дом из модели SketchUp, собранный в сцену Twinmotion | © Epic Games, обложка ролика на YouTube-канале Twinmotion (без плашки «Webinar») | https://www.youtube.com/watch?v=7JU9Mqm7pX8
shot2: /img/plaginy/twinmotion-direct-link/2.webp | Дом с зенитными окнами: рендер Twinmotion из инструкции по плагину для SketchUp | © Epic Games, документация Twinmotion на dev.epicgames.com | https://dev.epicgames.com/documentation/twinmotion/installing-the-datasmith-plugin-for-sketchup-pro-on-windows
shot3: /img/plaginy/twinmotion-direct-link/3.webp | Интерьер в Twinmotion: камера повторяет вид из SketchUp | © Epic Games, обложка ролика на YouTube-канале Twinmotion | https://www.youtube.com/watch?v=tEqIoFMgOfs
vid1: tqGTmEULx_4 | Плагин Datasmith Exporter для SketchUp Pro: установка и работа | Twinmotion | https://www.youtube.com/@twinmotion
vid2: 9V3_1gZQ8-g | Что нового в Twinmotion 2026.1 | Twinmotion | https://www.youtube.com/@twinmotion
---
**Twinmotion** — отдельная программа визуализации от Epic Games на движке Unreal. В SketchUp ставится только бесплатный плагин-мост. Через **Direct Link** он передаёт в Twinmotion геометрию, материалы и камеру и обновляет сцену при синхронизации. Второй путь — экспорт в файл Datasmith (.udatasmith), который Twinmotion или Unreal Engine откроют позже.

## Что умеет

Direct Link связывает открытые SketchUp и Twinmotion. В документации Epic для SketchUp указаны и Direct Link, и автоматическая синхронизация (Auto Sync). Экспорт Datasmith выручает, когда модель надо передать коллеге или открыть в Unreal Engine.

Всё остальное делается уже в Twinmotion: деревья, машины, люди, сезон и время суток, картинки, панорамы и ролики.

## Пример работы

Например, у вас модель жилого квартала. Отправляете её в Twinmotion через Direct Link. Там заменяете упрощённые деревья и машины моделями из библиотеки, ставите осень и вечернее солнце. Поправили в SketchUp высоту одного корпуса, синхронизировали, и Twinmotion подтянул изменения. Остаётся смонтировать ролик облёта.

## Ограничения

Официально Direct Link работает в SketchUp Pro 2020–2026, файл Datasmith можно получить начиная с SketchUp 2019. Про SketchUp 2027 Epic пока молчит: его нет ни в документации, ни в заметках к Twinmotion 2026.2 Preview.

Нужна сама Twinmotion, по странице плагина подходят версии с 2023.1 по 2026.1. Плагин есть для Windows и macOS. Русский интерфейс не заявлен. 5 марта 2022 года Epic Games объявила, что прекращает торговлю с Россией, но что это значит для Twinmotion, отдельно не объясняла (на 03.12.2026).

Честная оговорка: страница плагина на сайте Twinmotion при нашей проверке ответила ошибкой 403. Дату обновления (14 апреля 2026 года), список систем и бесплатность плагина мы взяли из поисковой выдачи этой страницы.

## Как установить

Плагин скачивается со [страницы плагинов на сайте Twinmotion](https://www.twinmotion.com/plugins/sketchup-pro). Есть он и в Extension Warehouse, но на 3 декабря 2026 года из России этот сайт отвечает ошибкой 403. Общий порядок установки расширений описан в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

А вы куда отправляете модель квартала: в Twinmotion, [Lumion](/plaginy/lumion-livesync/) или [D5](/plaginy/d5-render-sketchup/)?
