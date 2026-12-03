---
title: FredoCorner для SketchUp: скругление сложных углов
description: FredoCorner от Fredo6 скругляет и подрезает углы в SketchUp с переменным отступом. Платно, $30 бессрочно, пробный 15 дней. Не замена RoundCorner — данные 2026.
h1: FredoCorner: скругления и фаски на сложных телах
updated: 2026-12-03
keywords: fredocorner, fredocorner скачать, фредо корнер, скругление углов sketchup, переменный радиус скругления sketchup, fredo6 плагины
sources: https://community.sketchucation.com/topic/157526/plugin-fredocorner-v2-7a-31-mar-24, https://community.sketchucation.com/post/1606749, https://sketchucation.com/plugin/2120-fredocorner, https://community.sketchucation.com/post/1624145
kind: plugin
name: FredoCorner
author: Fredo6
summary: Скругления, фаски, Subdivision Mesh и Chop Corner с асимметричным и переменным отступом, предпросмотром и откатом
tasks: mebel, modelirovanie, 3d-pechat
license: trial
license_note: лицензия SketchUcation (SCFLicense), пробный период 15 дней с активации; в набор Fredo6Bundle не входит
price: $30 (~28 €) бессрочно, до 3 рабочих мест; Rush-лицензия на 21 день — $8 (~7 €)
price_usd: 30
version: 2.7a
released: 2024-03-31
su_min: 2017
su2027: unknown
su2027_note: Отдельного подтверждения нет; автор лечил жалобы из 2027 в LibFredo6 16.4a/16.4b — ставьте последнюю библиотеку
os: Windows, macOS
ru_ui: unknown
requires: LibFredo6 (бесплатно, последняя — 16.4b от 21.11.2026) и Sketchucation ExtensionStore для лицензии
author_activity: Fredo6 отвечает на форуме SketchUcation: 02.12.2026 в теме JointPushPull, 27.11.2026 в теме Animator; LibFredo6 16.4b выпустил 21.11.2026
status: alive
status_note: Файл плагина от 31.03.2024, но Fredo6 поддерживает его через обязательную библиотеку LibFredo6: версия 16.4b от 21.11.2026 заявлена совместимой с SketchUp 2027
checked: 2026-12-03
link_sketchucation: https://community.sketchucation.com/topic/157526/plugin-fredocorner-v2-7a-31-mar-24
check_sketchucation: 157526
shot1: /img/plaginy/fredocorner/1.webp | Четыре режима: скругление, фаска, подразделение (SubDiv) и Chop Corner | © Fredo6, первый пост темы на форуме SketchUcation | https://community.sketchucation.com/topic/157526/plugin-fredocorner-v2-7a-31-mar-24
shot2: /img/plaginy/fredocorner/2.webp | Chop Corner: скруглённые углы сцепленных блоков и отверстие | © Fredo6, его сообщение о выпуске v1.3a на SketchUcation | https://community.sketchucation.com/post/1552563
shot3: /img/plaginy/fredocorner/3.webp | Фаски на рёбрах кубиков-компонентов | © Fredo6, обложка ролика на его YouTube-канале Fredosix | https://www.youtube.com/watch?v=gZvPhEuoxmo
shot4: /img/plaginy/fredocorner/4.webp | Редактор отступов: линии смещения на рёбрах куба перед скруглением | © Fredo6, обложка ролика на его YouTube-канале Fredosix | https://www.youtube.com/watch?v=2P6_36nHtkQ
vid1: Meej4lO1_8g | FredoCorner: обзор и сравнение с RoundCorner | Fredosix | https://www.youtube.com/@Fredosix
vid2: ijMfE4yhmtM | FredoCorner: обзор интерфейса | Fredosix | https://www.youtube.com/@Fredosix
---
**FredoCorner** скругляет рёбра и обрабатывает углы на телах, где простые инструменты сдаются. Отступ можно сделать разным с двух сторон ребра и даже переменным по длине. Делает его Fredo6, автор [RoundCorner](/plaginy/roundcorner/). Путать их не надо: FredoCorner не наследник RoundCorner, автор поддерживает оба. Это два разных плагина с разными лицензиями и ценой.

## Что умеет

Режимов четыре: Round (скругление), Bevel (фаска), Subdivision Mesh и Chop Corner. Перед применением видно предпросмотр. Если результат не понравился, команда Repair откатывает скругление. Со сложными телами и триангуляцией в вершинах FredoCorner справляется лучше RoundCorner.

Чем они отличаются на практике? RoundCorner проще, вдвое дешевле, входит в набор Fredo6Bundle2022 и иногда срабатывает там, где FredoCorner ошибается. FredoCorner берёт режимами и переменным отступом. Модераторы SketchUcation советуют держать оба.

## Пример работы

Например, корпус акустической колонки. Переднюю панель хочется скруглить мягко, радиусом 5 мм, а заднюю почти незаметно, 2 мм. Задаёте переменный отступ, смотрите предпросмотр и применяете. Не понравилось, как легла кромка у динамика? Repair вернёт углы, и можно попробовать другой отступ.

## Ограничения

Файл плагина последний раз обновлялся 31 марта 2024 года (версия 2.7a). Совместимость с новыми SketchUp автор держит через бесплатную библиотеку LibFredo6: версия 16.4b от 21 ноября 2026 года заявлена совместимой с SketchUp 2027. Отдельного подтверждения именно для FredoCorner нет.

Из известных проблем автор сам называет модификаторы Ctrl и Alt на Mac и ошибки при слишком большом отступе. На очень мелкой геометрии, меньше тысячной доли дюйма, вылезают артефакты. Совет из темы: временно увеличить модель в 100 раз.

Цена $30, лицензия бессрочная на 3 рабочих места, пробный период 15 дней. Нужно на один проект? Есть Rush-лицензия на 21 день за $8. Русский интерфейс автор не упоминает, оплату из России мы не проверяли.

## Как установить

Файлы лежат на SketchUcation, в [теме автора](https://community.sketchucation.com/topic/157526/plugin-fredocorner-v2-7a-31-mar-24) и в PluginStore. Для скачивания нужна бесплатная учётная запись. Поставьте LibFredo6, Sketchucation ExtensionStore (через него идёт лицензия) и сам плагин: «Расширения → Менеджер расширений → Установить расширение». Подробности — в [инструкции по установке](/plaginy/kak-ustanovit-plagin/).
