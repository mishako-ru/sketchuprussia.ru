---
title: JointPushPull для SketchUp: толщина гнутым поверхностям
description: JointPushPull Interactive от Fredo6 выдавливает сразу много граней и даёт толщину гнутым поверхностям. Платно, $15, пробный 30 дней, работает в SketchUp 2027.
h1: JointPushPull Interactive: выдавливание кривых поверхностей
updated: 2026-12-03
keywords: jointpushpull, joint push pull скачать, джоинт пуш пул, толщина поверхности sketchup, выдавить кривую поверхность sketchup, fredo6 jointpushpull
sources: https://community.sketchucation.com/topic/143459/plugin-jointpushpull-interactive-v4.9a-02-apr-25, https://community.sketchucation.com/post/1614036, https://sketchucation.com/plugin/715-jointpushpull, https://community.sketchucation.com/post/1624486, https://community.sketchucation.com/post/1624145
kind: plugin
name: JointPushPull Interactive
author: Fredo6
summary: Тянет сразу много граней и криволинейные поверхности, придаёт им толщину, обрезает и выдавливает отверстия
tasks: modelirovanie, mebel, arhitektura
license: trial
license_note: лицензия SketchUcation (SCFLicense), пробный период 30 дней с первого запуска
price: $15 бессрочно, до 3 рабочих мест; в наборе Fredo6Bundle2022 (8 плагинов) — $50
price_usd: 15
version: 4.9a
released: 2025-04-02
su_min: 2017
su_max: 2027
su2027: yes
su2027_note: 01.12.2026 пользователь написал, что после перехода на 2027 набор не работает; автор ответил 02.12.2026: обновите LibFredo6 до 16.4
os: Windows, macOS
ru_ui: unknown
requires: LibFredo6 15.3a+ (для SketchUp 2027 — 16.4) и Sketchucation ExtensionStore 4.4.1+
author_activity: Fredo6 отвечает на форуме SketchUcation: 02.12.2026 в теме JointPushPull, 27.11.2026 в теме Animator; LibFredo6 16.4b выпустил 21.11.2026
status: alive
status_note: Файл плагина от 02.04.2025, но Fredo6 поддерживает его через обязательную библиотеку LibFredo6 (16.4b от 21.11.2026) и 02.12.2026 сам ответил на форуме, как запустить набор в SketchUp 2027
checked: 2026-12-03
link_sketchucation: https://community.sketchucation.com/topic/143459/plugin-jointpushpull-interactive-v4.9a-02-apr-25
check_sketchucation: 143459
shot1: /img/plaginy/jointpushpull/1.webp | Шесть режимов выдавливания: Normal, Vector, Joint, Extrude, Round, Follow | © Fredo6, первый пост темы на форуме SketchUcation | https://community.sketchucation.com/topic/143459/plugin-jointpushpull-interactive-v4.9a-02-apr-25
shot2: /img/plaginy/jointpushpull/2.webp | Molding под 85° на объёмной надписи: внутренний контур букв | © Fredo6, его сообщение в теме на форуме SketchUcation | https://community.sketchucation.com/post/1560755
shot3: /img/plaginy/jointpushpull/3.webp | Режим Molding: выдавливание контура фигуры с наклонными стенками | © Fredo6, обложка ролика на его YouTube-канале Fredosix | https://www.youtube.com/watch?v=OTBtdbBPhRs
shot4: /img/plaginy/jointpushpull/4.webp | Target Plane: грани блока выдавливаются до заданной плоскости | © Fredo6, обложка ролика на его YouTube-канале Fredosix | https://www.youtube.com/watch?v=2ASJZdM5LuA
vid1: q8pjXKzj4u4 | JointPushPull 4.0: обзор инструментов | Fredosix | https://www.youtube.com/@Fredosix
vid2: ccTNwTMkYuE | JointPushPull 4.0: основные операции | Fredosix | https://www.youtube.com/@Fredosix
---
**JointPushPull Interactive** решает старую беду «Тяни/Толкай»: штатный инструмент берёт одну плоскую грань, а гнутую поверхность из сотни граней не вытянуть. Плагин тянет все выделенные грани разом. Соседние грани при этом не расходятся, швы между ними плагин держит общими. Автор Fredo6, и работу плагина в SketchUp 2027 он подтвердил прямо, об этом ниже.

## Что умеет

Главный режим, Joint Push Pull, выдавливает грани с общими швами. Есть ещё Vector (вдоль заданного направления), Normal (по нормали каждой грани) и Extrude. Плагин придаёт поверхности толщину, выделяет грани сквозь группы, умеет случайное смещение и сужение. В версии 4.9 добавились обрезка и выдавливание отверстий.

## Пример работы

Например, мягкий диван. Спинку вы смоделировали изогнутой поверхностью, и теперь ей нужна толщина 18 мм, как у гнутой фанеры. Выделяете поверхность, включаете Joint Push Pull и задаёте 18 мм. Получается сплошная оболочка. Щелей на стыках граней нет. Тот же приём годится для кровли сложной формы или корпуса под 3D-печать.

## Ограничения

Версия 4.9a вышла 2 апреля 2025 года, новых файлов с тех пор не было. Зато автор на связи. 1 декабря 2026 года пользователь написал в теме, что после перехода на SketchUp 2027 набор не работает. На следующий день Fredo6 ответил: достаточно обновить LibFredo6 до 16.4. Отсюда и наша отметка о поддержке 2027.

Официально: SketchUp 2017 и новее, Windows и macOS. Нужна LibFredo6 версии 15.3a и новее, для 2027 — 16.4. Ещё понадобится Sketchucation ExtensionStore 4.4.1+. Лицензия стоит $15, бессрочная, на 3 рабочих места, пробный период 30 дней. В наборе Fredo6Bundle2022 восемь плагинов за $50.

У автора есть и старая бесплатная JointPushPull Classic 2.2a 2017 года, но она устарела. Русский интерфейс автор не упоминает, оплату из России мы не проверяли.

## Как установить

Скачивайте с SketchUcation, из [темы автора](https://community.sketchucation.com/topic/143459/plugin-jointpushpull-interactive-v4.9a-02-apr-25) или PluginStore, нужна бесплатная учётная запись. Поставьте LibFredo6 (для 2027 версии 16.4), Sketchucation ExtensionStore и сам плагин: «Расширения → Менеджер расширений → Установить расширение». По шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).
