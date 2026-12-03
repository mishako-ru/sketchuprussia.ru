---
title: V-Ray для SketchUp: фотореалистичный рендер
description: V-Ray 7 для SketchUp от Chaos: платный рендер на CPU и GPU с пробным периодом 30 дней. Update 5 вышел в ноябре 2026 и работает в SketchUp 2027.
h1: V-Ray для SketchUp: фотореалистичный рендер прямо в модели
kind: plugin
name: V-Ray for SketchUp
author: Chaos
country: BG
summary: Фотореалистичный рендер в SketchUp: материалы, свет, камеры, расчёт на CPU и GPU, интерактивный режим, рассеивание объектов, ИИ-инструменты в версии 7.5
tasks: render, interer, arhitektura
license: trial
license_note: Подписка с автопродлением, пробный период 30 дней
price: V-Ray Solo — $540 в год (оплата за год, одна именная лицензия), без налогов; Premium и Collection дороже
price_usd: 540
version: 7.50.00 (V-Ray 7, Update 5)
released: 2026-11-05
su_min: 2021
su_max: 2027
su2027: yes
su2027_note: Chaos 29.10.2026: поддержка SketchUp 2027 появилась в V-Ray 7 Update 4.3; в заметках к 7.50.00 есть раздел о SketchUp 2027, сотрудник Chaos на форуме 10.11.2026 подтвердил совместимость
os: Windows, macOS
ru_ui: unknown
author_activity: В 2026 году Chaos выпустила Update 3 (апрель), Update 4.3 (29.10) и Update 5 (05.11); сотрудники отвечают на forums.chaos.com (до 16.11.2026)
checked: 2026-12-03
link_site: https://www.chaos.com/vray/sketchup
link_docs: https://documentation.chaos.com/space/VSKETCHUP/1440907794/7.50.00
keywords: v-ray для sketchup, vray sketchup скачать, вирей для скетчап, рендер в sketchup, v-ray sketchup 2027, визуализация интерьера в sketchup
sources: https://www.chaos.com/vray/sketchup, https://documentation.chaos.com/space/VSKETCHUP/1440907794/7.50.00, https://forums.chaos.com/t/192370
updated: 2026-12-03
shot1: /img/plaginy/v-ray-sketchup/1.webp | Napoli House: вилла с бассейном на закате, рендер V-Ray по модели SketchUp | © Ted Vitale (VoxlVision) / Chaos, страница V-Ray для SketchUp на chaos.com | https://www.chaos.com/vray/sketchup
shot2: /img/plaginy/v-ray-sketchup/2.webp | Тёмная гостиная-лофт с люстрой: интерьерный рендер V-Ray | © Anh Vu Nguyen / Chaos, страница V-Ray для SketchUp на chaos.com | https://www.chaos.com/vray/sketchup
shot3: /img/plaginy/v-ray-sketchup/3.webp | Интерьер с кожаным диваном: мебель и растения из библиотеки Chaos Cosmos | © Chaos, страница V-Ray для SketchUp на chaos.com | https://www.chaos.com/vray/sketchup
shot4: /img/plaginy/v-ray-sketchup/4.webp | Белая макетная подача квартала с деревянными домами | © Bartłomiej Ordon / Chaos, страница V-Ray для SketchUp на chaos.com | https://www.chaos.com/vray/sketchup
vid1: maC2YU1HTYg | V-Ray для SketchUp: первые шаги | Chaos V-Ray | https://www.youtube.com/@ChaosV-Ray
vid2: zZLErsbI18o | Что нового в V-Ray 7 для SketchUp | Chaos V-Ray | https://www.youtube.com/@ChaosV-Ray
---
**V-Ray** от Chaos считает фотореалистичные картинки прямо в SketchUp. Материалы, свет и камеры настраиваются на панелях V-Ray поверх вашей модели, а кадр рендерится на процессоре или видеокарте. Весь рендер ставится в SketchUp целиком, отдельную программу запускать не нужно. В этом отличие от связок с [D5 Render](/plaginy/d5-render-sketchup/), [Twinmotion](/plaginy/twinmotion-direct-link/) или [Lumion](/plaginy/lumion-livesync/), где сцену доводят в другом приложении.

## Что умеет

Рендер на CPU и GPU, а с версии 7.5 и на видеокартах AMD через HIP. Интерактивный режим обновляет картинку, пока вы двигаете свет и меняете материалы. Есть рассеивание объектов, поддержка 3D Gaussian Splats и библиотека ассетов Chaos Cosmos.

В V-Ray 7.5 (Update 5, 5 ноября 2026 года) появились ИИ-инструменты: ассистент, MCP-сервер, импорт ИИ-ассетов из Chaos Cosmos и анимированные люди Chaos Anima.

## Пример работы

Например, гостиная, смоделированная в SketchUp. Материалы для пола, дивана и штор берёте из Chaos Cosmos. Включаете солнце и небо. Потом запускаете интерактивный рендер и крутите солнце, пока полоса света не ляжет на пол как надо. Финальный кадр сохраняете в 4K.

## Ограничения

Только подписка. Тариф Solo стоит $540 в год без налогов, Premium и Collection дороже. Перед покупкой можно 30 дней пользоваться пробной версией.

При выходе седьмая версия поддерживала SketchUp начиная с 2021-го. Поддержка SketchUp 2027 появилась в Update 4.3 и подтверждена для 7.50.00. Работает на Windows и macOS; с лицензией SketchUp Studio на Mac порядок установки свой, он описан на [форуме Chaos](https://forums.chaos.com/t/192370). О русском интерфейсе Chaos не сообщает, в 7.5 добавили только испанский. Официальных заявлений о продажах в России Chaos не делала (на 03.12.2026).

## Как установить

V-Ray скачивается с [сайта Chaos](https://www.chaos.com/vray/sketchup) после входа в учётную запись Chaos. Это установщик, а не файл .rbz: он сам добавляет V-Ray в SketchUp, и через «Расширения → Менеджер расширений» ставить ничего не нужно. Что делать с обычными расширениями в .rbz, рассказано в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

А на чём вы считаете картинки: на процессоре или на видеокарте?
