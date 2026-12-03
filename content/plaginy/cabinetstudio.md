---
title: CabinetStudio для SketchUp: смета, раскрой, GibLab
description: CabinetStudio — плагин для мебели в SketchUp из Новосибирска: смета в PDF, раскрой ЛДСП, присадка и выгрузка в GibLab. От 300 ₽ в месяц, 7 дней бесплатно.
h1: CabinetStudio: смета, раскрой и присадка для корпусной мебели в SketchUp
keywords: cabinetstudio, cabinet studio sketchup, кабинет студио, шкафы и корпусная мебель в sketchup, плагин смета мебели sketchup, sketchup гиблаб, раскрой лдсп sketchup
related: plaginy/opencutlist, plaginy/kak-ustanovit-plagin
sources: https://cabinetstudio.ru/, https://cabinetstudio.ru/skachat/, https://cabinetstudio.ru/ustanovka-plagina-sketchup/, https://t.me/cabinetstudio
kind: plugin
name: CabinetStudio
author: CabinetStudio, Новосибирск (основатель — Сергей Паршин)
country: RU
ru_author: yes
summary: Библиотека модулей, смета по прайсам поставщиков с выгрузкой в PDF, карты раскроя, присадка и фрезеровка, выгрузка деталей в GibLab
tasks: mebel, import-eksport
license: trial
license_note: Подписка за ПК, до 5 ПК в одном кабинете, каждый следующий на 80 % дороже. После регистрации 7 дней тарифа «Эксперт» бесплатно
price: Базовая — 300 ₽ в месяц; Профи — 600 ₽ в месяц или 6 048 ₽ в год; Эксперт — 900 ₽ в месяц или 9 072 ₽ в год
version: 3.1.2
released: 2026-11-09
su2027: unknown
su2027_note: На сайте — «актуальная версия SketchUp», конкретные версии и 2027 не названы (03.12.2026)
os: Windows
ru_ui: yes
author_activity: С 30.08 по 09.11.2026 на странице загрузки вышло 90 версий, от 1.0.1 до 3.1.2; в Telegram-канале 11 участников
checked: 2026-12-03
link_site: https://cabinetstudio.ru/
link_tg: https://t.me/cabinetstudio
check_url: https://cabinetstudio.ru/skachat/
check_regex: v(?P<version>\d+\.\d+\.\d+)\D{0,120}?(?P<date>\d{4}-\d{2}-\d{2})
updated: 2026-12-03
shot1: /img/plaginy/cabinetstudio/1.webp | Окно «Смета»: материал, кромка, цены поставщика и итоговая стоимость | © CabinetStudio, главная страница cabinetstudio.ru | https://cabinetstudio.ru/
shot2: /img/plaginy/cabinetstudio/2.webp | Карта раскроя листа ЛДСП 2800×2070 мм с названиями и размерами деталей | © CabinetStudio, cabinetstudio.ru | https://cabinetstudio.ru/raskroy-ldsp-sketchup/
shot3: /img/plaginy/cabinetstudio/3.webp | Окно присадки: отверстия на полке с диаметром, глубиной и координатами | © CabinetStudio, cabinetstudio.ru | https://cabinetstudio.ru/prisadka-sketchup/
shot4: /img/plaginy/cabinetstudio/4.webp | Нижний модуль с четырьмя ящиками из библиотеки CabinetStudio | © CabinetStudio, cabinetstudio.ru | https://cabinetstudio.ru/biblioteka-moduley-sketchup/
---
**CabinetStudio** — мебельная надстройка из Новосибирска, которая считает деньги и готовит детали к производству. Модули берутся из библиотеки, смета собирается по прайсам поставщиков и выгружается в PDF. На старших тарифах добавляются раскрой ЛДСП, присадка, фрезеровка и выгрузка в GibLab. Плагин молодой: версия 1.0.1 на странице загрузки датирована 30 августа 2026 года, а к 9 ноября их набралось девяносто.

## Что умеет

Возможности делятся по тарифам. На «Базовой» есть библиотека модулей и материалов, замена по щелчку, таблица деталей, смета с выгрузкой в PDF и прайсы. «Профи» добавляет карты раскроя, парсер цен поставщиков и выгрузку файлов в GibLab.

Самый полный тариф, «Эксперт», умеет присадку (конфирмат, шкант, минификс, Rafix) и крепёж по стыкам. Ещё в нём фрезеровка радиусов, вырезов, карманов и пазов, и всё это вместе со сверловкой уходит в GibLab.

## Пример работы

Например, шкаф-купе. Его собирают из модулей библиотеки, в смету подтягиваются цены поставщика, и клиент получает PDF. Детали с присадкой отправляются в GibLab на раскрой. Похожие задачи решают [SUF](/plaginy/suf-sketchup-furniture/) и [EasyKitchen](/plaginy/easykitchen/), а для одного раскроя без сметы хватит бесплатного [OpenCutList](/plaginy/opencutlist/).

## Ограничения

Только Windows. Автор пишет про «актуальную версию SketchUp» и конкретных номеров не называет, про 2027 на сайте ничего нет. Подписка помесячная или годовая и привязана к компьютеру, второй и следующие ПК на 80 % дороже первого. Сообщество пока маленькое: в Telegram-канале 11 человек, так что ответы ищите на сайте. Интерфейс на русском.

## Как установить

Скачайте файл .rbz последней версии на [странице загрузки](https://cabinetstudio.ru/skachat/), старые версии там остались только в истории изменений. Дальше откройте «Расширения → Менеджер расширений → Установить расширение» (по шагам — в [нашей инструкции](/plaginy/kak-ustanovit-plagin/)) и войдите с той же учётной записью, что на сайте. После входа включаются 7 дней тарифа «Эксперт», и можно сразу считать смету по своей модели.

Девяносто версий за два с небольшим месяца. Автор явно не спит, посмотрим, что будет к весне.
