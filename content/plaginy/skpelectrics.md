---
title: skpelectrics для SketchUp: кабельный журнал бесплатно
description: skpelectrics — бесплатный плагин для SketchUp с открытым кодом: длина кабеля по линиям модели, кабельный журнал, гофра и штробы. Версия 1.0.1, октябрь 2026.
h1: skpelectrics: бесплатный подсчёт кабеля и кабельный журнал в SketchUp
keywords: skpelectrics, skpelectrics скачать, плагин для электрики sketchup бесплатно, кабельный журнал sketchup, подсчет кабеля sketchup, электрика в скетчап
related: plaginy/craftelectric-tools, plaginy/k2a-elektrika, plaginy/kak-ustanovit-plagin
sources: https://github.com/lvm444/skpelectrics, https://github.com/lvm444/skpelectrics/releases, https://t.me/skpelectrics
kind: plugin
name: skpelectrics
author: lvm444 (GitHub)
ru_author: yes
summary: Длина кабеля по линиям в модели, кабельный журнал, справочник материалов на метр линии, учёт штроб и скрытой прокладки
tasks: interer, chertezhi, avtomatizaciya
license: free
license_note: MIT, открытый код на GitHub
price: бесплатно
version: 1.0.1
released: 2026-10-30
su2027: unknown
su2027_note: Поддерживаемые версии SketchUp в README не указаны, про 2027 сведений нет (03.12.2026)
ru_ui: yes
author_activity: Выпуск 1.0.1 на GitHub — 30.10.2026, тестовая сборка — 08.08.2026; чат в Telegram — 32 участника
checked: 2026-12-03
link_github: https://github.com/lvm444/skpelectrics
link_tg: https://t.me/skpelectrics
check_github: lvm444/skpelectrics
updated: 2026-12-03
shot1: /img/plaginy/skpelectrics/report.png | Отчёт «Данные линий»: длина кабеля и штробы по каждой группе | © lvm444, файл report_example.png из репозитория skpelectrics, лицензия MIT | https://github.com/lvm444/skpelectrics
shot2: /img/plaginy/skpelectrics/wire.png | Выбор способа прокладки провода для участка линии | © lvm444, файл create_wire_example.png из репозитория skpelectrics, лицензия MIT | https://github.com/lvm444/skpelectrics
---
**skpelectrics** — бесплатный плагин с открытым кодом, который считает кабель по линиям, нарисованным в модели. Каждая линия — это группа с именем по шаблону «код, тип, помещение». Из таких групп плагин собирает кабельный журнал и отчёт по материалам. Подойдёт тем, кто рисует электрику в SketchUp и не хочет платить подписку.

## Что умеет

Имя группы вроде «09-РОЗ-ГОСТ Гостиная розетки» плагин разбирает сам: 09 означает код линии, РОЗ розеточную группу, ГОСТ гостиную. С версии 0.4 есть справочник материалов на метр линии. Скажем, на метр линии РОЗ уходит метр ВВГнг 3×2,5 и метр гофры 20 мм, и плагин считает их на весь проект.

Для участков в штробе можно указать способ прокладки. Есть справочник меток с цветами и иерархией: с ним разом прячутся, например, все слаботочные линии. Отчёт переносится кнопкой «Скопировать таблицу» в Excel или Google Таблицы.

## Пример работы

Например, квартира. По стенам рисуются линии розеточных и световых групп, каждая группируется и получает имя по шаблону. Потом в меню «Расширения → skpelectrics» выбирается «Сформировать кабельный журнал», и у вас длины по группам и расход гофры для закупки. Платный вариант с расстановкой механизмов — [Craftelectric Tools](/plaginy/craftelectric-tools/), бесплатный с автотрассами — [K2A Электрика](/plaginy/k2a-elektrika/).

## Ограничения

Про расстановку розеток в README ничего нет: линии кабеля вы рисуете сами. Поддерживаемые версии SketchUp там тоже не указаны, работа в 2027 не проверена. Проект небольшой (9 звёзд на GitHub), зато выпуски идут регулярно: 0.9.4 в январе, 1.0.0 в марте и 1.0.1 в октябре 2026 года. Интерфейс на русском. У сайта проекта на 3 декабря 2026 года проблемы с сертификатом, поэтому скачивайте с GitHub.

## Как установить

Файл skpelectrics-1_0_1.rbz лежит на странице [выпусков на GitHub](https://github.com/lvm444/skpelectrics/releases/latest). В SketchUp откройте «Расширения → Менеджер расширений → Установить расширение» и укажите файл, по шагам — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/). Пожелания автор собирает в [чате Telegram](https://t.me/skpelectrics).

Шаблон имён кажется мелочью, но приучает к порядку. Как вы называете группы у себя?
