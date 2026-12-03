---
title: Eneroth Townhouse System для SketchUp: застройка улиц
description: Eneroth Townhouse System расставляет ряды городских домов по шаблонам вдоль улицы в SketchUp. Бесплатно, открытый код MIT, версия 1.1.4 от марта 2026 года.
h1: Eneroth Townhouse System: ряды городских домов по шаблонам
keywords: eneroth townhouse system, eneroth sketchup, энерот, плагин для застройки sketchup, городские дома sketchup, townhouse system скачать
sources: https://github.com/Eneroth3/townhouse-system, https://github.com/Eneroth3/townhouse-system/releases/tag/1.1.4, https://forums.sketchup.com/t/eneroth-townhouse-system/296531
kind: plugin
name: Eneroth Townhouse System
author: Christina Eneroth (Eneroth3)
summary: Расставляет ряды городских домов из шаблонов вдоль кромки квартала, с непрямыми углами и торцевыми фронтонами
tasks: arhitektura, modelirovanie, avtomatizaciya
license: free
license_note: Открытый код, лицензия MIT
price: бесплатно
version: 1.1.4
released: 2026-03-27
su_min: 2015
su2027: unknown
su2027_note: Заявлений о 2027 нет. Вызовов, удалённых в Ruby 3.x (Fixnum, File.exists?), в коде плагина нет, но проверку в 2027 никто не публиковал
os: Windows, macOS (по коду; автор не подтверждает)
ru_ui: unknown
author_activity: Christina Eneroth ведёт и другие репозитории на GitHub: scale-lib — 19.11.2026, component-to-group — 05.10.2026; в теме плагина на форуме SketchUp отвечала 25.03.2026
checked: 2026-12-03
link_github: https://github.com/Eneroth3/townhouse-system
link_docs: https://github.com/Eneroth3/townhouse-system/blob/master/README.md
link_forum: https://forums.sketchup.com/t/eneroth-townhouse-system/296531
check_github: Eneroth3/townhouse-system
check_discourse: 296531
updated: 2026-12-03
shot1: /img/plaginy/eneroth-townhouse-system/spread.png | Окна расставлены по фасаду с отступом и равным шагом | © Christina Eneroth, папка docs репозитория townhouse-system, лицензия MIT | https://github.com/Eneroth3/townhouse-system/tree/master/src/ene_buildings/docs
shot2: /img/plaginy/eneroth-townhouse-system/aligned.png | Фасад из шаблона: окна, руст на углах, цоколь | © Christina Eneroth, папка docs репозитория townhouse-system, лицензия MIT | https://github.com/Eneroth3/townhouse-system/tree/master/src/ene_buildings/docs
---
**Eneroth Townhouse System** рисует ряды городских домов вдоль кромки квартала. Проводите путь по улице, и плагин расставляет вдоль него дома из шаблонов, справляясь с непрямыми углами и торцевыми фронтонами. Пригодится для градостроительных и исторических моделей, где один дом, скопированный двадцать раз, сразу выдаёт себя. Код открыт под лицензией MIT, автор плагина Christina Eneroth.

## Что умеет

Путь застройки можно поменять уже после построения, свойства каждого здания тоже правятся по отдельности. Шаблоны домов делаются во встроенном редакторе, так что набор не ограничен тем, что идёт в комплекте.

## Пример работы

Например, модель старого центра города, где улица изгибается дугой. По её кромке вы проводите путь, и плагин расставляет кирпичные и оштукатуренные дома из шаблонов. На поворотах углы сходятся без ручной подрезки.

## Ограничения

Автор сама пишет в README, что проект ранний и код в нём не образцовый. Изменения Ruby в SketchUp 2023 и 2024 ломали построение углов и старые части кода. Christina чинила это осенью 2024 года, а в марте 2026-го снова обновила плагин под свежую версию SketchUp. Минимальная версия SketchUp 2015. Про 2027 заявлений нет. Вызовов, которые убрали в Ruby 3.x, в коде не видно, но проверку в 2027 никто не публиковал.

С шаблонами осторожнее. До версии 1.1.4 свои шаблоны хранились в папке плагина, и обновление через «Менеджер расширений» их стирало. В 1.1.4 их перенесли в папку пользователя, но при первом переходе со старой версии это не спасает: сделайте копию шаблонов заранее. Есть ли русский интерфейс, автор не пишет.

## Как установить

Официально плагин раздаётся через Extension Warehouse, но на 3 декабря 2026 года из России сайт отвечает ошибкой 403. Код лежит на GitHub (кнопка Code → Download ZIP), готового файла .rbz в выпуске нет. Файл .rbz по сути zip-архив, поэтому его можно собрать самим: упакуйте содержимое папки src (файл ene_buildings.rb и папку ene_buildings) в zip и поменяйте расширение на .rbz. Ставится он через «Расширения → Менеджер расширений → Установить расширение», по шагам это в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

Ряд из двадцати домов с поворотом улицы вручную занимает вечер копирования. Здесь хватит одного пути.
