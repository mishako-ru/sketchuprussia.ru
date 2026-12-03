---
title: Monsieur Bézier для SketchUp: перо для кривых Безье
description: Monsieur Bézier — бесплатный плагин для SketchUp 2024–2026 с русским интерфейсом: перо для кривых Безье, как в векторных редакторах. Версия 1.0, сентябрь 2026.
h1: Monsieur Bézier: перо для кривых Безье в SketchUp
keywords: monsieur bezier, месье безье, кривые безье sketchup, перо безье sketchup, сплайн в sketchup, плагин для кривых sketchup
related: plaginy/bezierspline, plaginy/kak-ustanovit-plagin
sources: https://github.com/B-A-community/monsieur-bezier, https://github.com/B-A-community/monsieur-bezier/blob/main/CHANGELOG.md, https://github.com/B-A-community/monsieur-bezier/releases
kind: plugin
name: Monsieur Bézier
author: B&A community (GitHub)
ru_author: yes
summary: Перо для кривых Безье, как в векторных редакторах: угловые и гладкие узлы, замкнутые кривые, число сегментов на пролёт
tasks: modelirovanie
license: free
license_note: Apache-2.0, открытый код на GitHub
price: бесплатно
version: 1.0
released: 2026-09-27
su_min: 2024
su_max: 2026
su2027: unknown
su2027_note: Автор проверил версию 1.0 в SketchUp 2024, 2025 и 2026 на Windows; 2027 не упомянута (03.12.2026)
os: Windows
ru_ui: yes
author_activity: Выпуск 1.0 и последние правки в репозитории — 27.09.2026; соседние плагины B&A обновлялись 25.10.2026
checked: 2026-12-03
link_github: https://github.com/B-A-community/monsieur-bezier
check_github: B-A-community/monsieur-bezier
updated: 2026-12-03
icon: /img/plaginy/ba-monsieur-bezier/icon.svg
icon_credit: © B&A community, репозиторий на GitHub
---
**Monsieur Bézier** добавляет в SketchUp перо для кривых Безье, которое ведёт себя как в векторных редакторах. Клик ставит угловой узел, клик с протяжкой даёт гладкий узел с ручкой, клик по первому узлу замыкает кривую. Плагин сделали по заявке из чата архитекторов, где жаловались, что сплайнов Безье в SketchUp не хватает.

Одна оговорка. В описании репозитория до сих пор написано про фаску и скругление рёбер, но в тестовой версии 0.4 их убрали, и в 1.0 осталось только перо.

## Что умеет

Число сегментов на пролёт задаётся в поле ввода, от 1 до 200, по умолчанию 12. Esc убирает последний узел, Enter или двойной клик заканчивают кривую. Каждый пролёт между узлами ложится отдельной кривой, его можно выделить одним кликом и поправить, а всю цепочку — тройным. Прямой участок между двумя угловыми узлами остаётся одним ребром, без лишних вершин. Для инструмента «Ведение» это по-прежнему один путь, а Ctrl+Z снимает всю кривую разом.

## Пример работы

Например, изогнутая садовая дорожка. Пером рисуется плавная линия из нескольких гладких узлов, потом по ней «Ведением» протягивается профиль бордюра. Тот же приём годится для волнистого края столешницы или перил.

## Ограничения

Автор проверял версию 1.0 в SketchUp 2024, 2025 и 2026 на Windows. Про macOS и 2027 ничего не сказано. Русский и английский интерфейс выходят разными архивами. Скруглять рёбра плагин больше не умеет: для этого посмотрите [RoundCorner](/plaginy/roundcorner/) или [FredoCorner](/plaginy/fredocorner/). Если нужны сплайны других типов, есть [BezierSpline](/plaginy/bezierspline/) от Fredo6.

## Как установить

На странице [выпуска 1.0](https://github.com/B-A-community/monsieur-bezier/releases/tag/v1.0) скачайте архив monsieur_bezier-1.0-rus.zip (или -eng). В нём файл .rbz и короткая инструкция в PDF. Установите .rbz через «Расширения → Менеджер расширений → Установить расширение» и перезапустите SketchUp, подробнее — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/). Пропала панель? Включите её в «Вид → Панели инструментов».

Рисовать плавные кривые в SketchUp дугами по три штуки — сомнительное удовольствие. Попробуйте перо и расскажите, привыкли ли руки.
