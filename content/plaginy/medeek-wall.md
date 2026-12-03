---
title: Medeek Wall для SketchUp: каркасные стены дома
description: Medeek Wall строит каркасные стены с проёмами, перемычками и обшивкой в SketchUp. Платно: $180 бессрочно или $70 в год. Версия 4.7.6, ноябрь 2026.
h1: Medeek Wall: каркасные стены дома в SketchUp до последней стойки
keywords: medeek wall, медик волл, medeek wall скачать, каркасный дом в sketchup плагин, плагин для стен sketchup, medeek на русском
sources: https://design.medeek.com/resources/medeekwallplugin.pl, https://design.medeek.com/resources/wallpluginchangelog.html, https://community.sketchucation.com/topic/154766, https://forums.sketchup.com/t/medeek-wall/40364
kind: plugin
name: Medeek Wall
author: Medeek Design
summary: Параметрические каркасные стены: стойки, обвязки, перемычки, проёмы окон, дверей и гаражных ворот, обшивка и отделка
tasks: arhitektura, modelirovanie, avtomatizaciya
license: trial
license_note: Пробная версия на 30 дней с ограничениями параметров и размеров проёмов; бессрочная лицензия (работает и без продления) или годовая подписка; до трёх компьютеров одновременно
price: $180 бессрочно (обновления и поддержка со второго года — $90 в год); подписка — $70 в год
price_usd: 180
version: 4.7.6
released: 2026-11-22
su_min: 2017
su_max: 2027
su2027: yes
su2027_note: На странице плагина в списке поддерживаемых — SketchUp Pro 2027 64-bit (проверено 03.12.2026). Отдельной записи про 2027 и Ruby 3.4 в журнале изменений нет
os: Windows, macOS
ru_ui: no
author_activity: Выпуски почти каждый месяц: 4.7.4 — 19.10.2026, 4.7.5 — 13.11.2026, 4.7.6 — 22.11.2026; последнее сообщение автора в теме SketchUcation — 23.11.2026
checked: 2026-12-03
link_site: https://design.medeek.com/resources/medeekwallplugin.pl
link_docs: https://design.medeek.com/resources/wallpluginchangelog.html
link_sketchucation: https://sketchucation.com/plugin/2081-medeek_wall_plugin
link_forum: https://forums.sketchup.com/t/medeek-wall/40364
check_sketchucation: 154766
check_discourse: 40364
updated: 2026-12-03
shot1: /img/plaginy/medeek-wall/1.webp | Каркас стен с проёмами по плану дома | © Medeek Design, страница плагина на design.medeek.com | https://design.medeek.com/resources/medeekwallplugin.pl
shot2: /img/plaginy/medeek-wall/2.webp | Балки, уложенные на каркасные стены | © Medeek Design, страница плагина на design.medeek.com | https://design.medeek.com/resources/medeekwallplugin.pl
shot3: /img/plaginy/medeek-wall/3.webp | Стены с проёмами и аркой, штукатурка и отделка цоколя | © Medeek Design, страница плагина на design.medeek.com | https://design.medeek.com/resources/medeekwallplugin.pl
shot4: /img/plaginy/medeek-wall/4.webp | Узел стены: фундамент, обвязка, перекрытие и облицовка кирпичом | © Medeek Design, первый пост темы Medeek Wall на форуме SketchUcation | https://community.sketchucation.com/topic/154766/medeek-wall-plugin
vid1: FWr1oFVTwOs | Medeek Wall, урок 1: обзор | Medeek Design | https://www.youtube.com/@medeekdesign
vid2: zFc2-7SXM_0 | Medeek Wall, урок 2: рисуем стены | Medeek Design | https://www.youtube.com/@medeekdesign
---
**Medeek Wall** строит стены дома вместе с каркасом: стойки, верхние и нижние обвязки, перемычки над проёмами. В стену сразу встают окна, двери и гаражные ворота, снаружи ложатся обшивка и отделка. В 2026 году к ним добавились стальные колонны, лестницы и ограждения. Плагин рассчитан на каркасное домостроение и нужен тем, кому модель дома нужна «до бруска», а не коробкой из граней.

## Что умеет

Стена задаётся параметрами: высота, сечение и шаг стоек, обвязки, обшивка. Проёмы плагин вырезает сам и ставит над ними перемычки. Готовую стену можно править теми же параметрами, не перерисовывая. Стены, лестницы, ограждения, балки и стойки работают и в метрике, а вот инженерный расчёт остаётся только в американских единицах. Через API плагин связан с другими расширениями Medeek, в том числе с [Medeek Truss](/plaginy/medeek-truss/) для кровли.

## Пример работы

Например, каркасный дом 9×12 м. Обводите контур этажа, задаёте высоту стен 2,7 м и шаг стоек 600 мм, и плагин собирает каркас. Потом вставляете окна, и над каждым проёмом появляется перемычка. Остаётся накрыть дом крышей.

## Ограничения

Нормы и технология в плагине американские, хотя метрику автор чинит усердно: в 4.7.6 исправлены метрические ошибки в 16 файлах. Интерфейс пока только английский. Русский и другие языки автор обещает, перевод в работе. Нужен SketchUp 2017 или новее на Windows или macOS. SketchUp Pro 2027 стоит в списке поддерживаемых, хотя отдельной записи про 2027 в журнале изменений нет.

Лицензий две. Бессрочная стоит $180 и работает без продления, а продление за $90 в год со второго года даёт обновления и поддержку. Подписка стоит $70 в год, и без активной подписки плагин теряет полную функциональность. Обе ставятся на три компьютера одновременно. Условий для России автор не публикует.

## Как установить

Файл .rbz лежит на странице плагина на сайте design.medeek.com. Пробная версия на 30 дней включается серийным номером TRIAL и ограничивает часть параметров и размеры проёмов, а после срока позволяет только править уже построенные стены. Ставится плагин через «Расширения → Менеджер расширений → Установить расширение», по шагам это есть в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).

Дом от фундамента до конька у Medeek собирается несколькими плагинами. Стены обычно идут первыми.
