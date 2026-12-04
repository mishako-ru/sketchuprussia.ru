---
title: Консоль Ruby в SketchUp: первый скрипт за 5 минут
description: Консоль Ruby в SketchUp: где открыть в 2027, первый скрипт (коробка и столбики забора), запуск .rb, документация Ruby API и как писать скрипты с ИИ.
h1: Консоль Ruby в SketchUp: первый скрипт за 5 минут
updated: 2026-11-28
keywords: sketchup ruby console, sketchup run ruby script, sketchup ruby script examples, sketchup ruby api, sketchup скрипт, ии для скетчап
related: plaginy/kak-ustanovit-plagin, obuchenie/gruppy-i-komponenty, sketchup-2027/chto-novogo
sources: https://developer.sketchup.com/therubyconsole, https://help.sketchup.com/en/release-notes/sketchup-desktop-20270, https://ruby.sketchup.com/Sketchup/Model.html, https://ruby.sketchup.com/Sketchup/Entities.html, https://ruby.sketchup.com/Sketchup/Face.html, https://ruby.sketchup.com/Numeric.html, https://ruby.sketchup.com/Geom/Transformation.html, https://ruby.sketchup.com/Sketchup/DefinitionList.html, https://ruby.sketchup.com/Sketchup/ComponentDefinition.html, https://help.sketchup.com/en/sketchup/developing-tools-sketchup-ruby-api-and-console
cover: /covers/avtomatizaciya-ruby-console.png
---
**Консоль Ruby** (Ruby Console) — окно внутри SketchUp, куда можно вводить команды на языке Ruby. Открывается она через **Extensions → Developer → Ruby Console**, а в SketchUp 2027 её можно закрепить в интерфейсе и на Windows, и на macOS. Вставьте код, нажмите Enter, и SketchUp его выполнит: построит геометрию, расставит объекты или посчитает компоненты. Ниже три рабочих примера, запуск файлов .rb, где искать документацию Ruby API и как поручить написание скриптов ИИ-ассистенту, не рискуя моделью.

## Где открыть консоль Ruby

1. Откройте меню **Extensions → Developer → Ruby Console**. В русском интерфейсе это меню «Расширения» и в нём подменю для разработчиков. В старых версиях консоль была в меню «Окно» (Window).
2. В **SketchUp 2027** консоль стала закрепляемой: её можно пристыковать рядом с моделью, как другие панели. Ещё в 2027 можно открыть [несколько моделей во вкладках](/sketchup-2027/vkladki/) одного окна SketchUp, и тогда скрипт работает с моделью в активной вкладке.
3. Проверьте, что консоль работает: введите `1 + 2` и нажмите Enter, должно появиться `3`. Команда `Sketchup.version` покажет версию программы. Очистить консоль можно командой `SKETCHUP_CONSOLE.clear` или просто `cls`.

Если консоль нужна часто, назначьте ей сочетание клавиш, как описано в статье [горячие клавиши SketchUp](/obuchenie/goryachie-klavishi/). Консоль есть только в настольной версии: в веб-версии и на iPad её нет.

Штатная консоль аскетичная: ни подсветки, ни автодополнения. Их добавляет бесплатный [Ruby Console+](/plaginy/ruby-console-plus/), но последний выпуск у него 2024 года, и в SketchUp 2027 он может не загрузиться. Подробности — в карточке плагина.

## Три правила до первого скрипта

- **Единицы измерения.** Внутри API все длины хранятся в дюймах. Число `600` означает 600 дюймов, то есть больше 15 метров. Миллиметры пишите так: `600.mm`. Так же работают `60.cm` и `2.m`. Обратно в миллиметры длину переводит `.to_mm`.
- **Куда рисовать.** `model.active_entities` — то, что сейчас открыто для редактирования (группа, компонент или вся модель). `model.entities` — всегда корень модели.
- **Одна отмена.** Оберните действия скрипта в `model.start_operation('Название', true)` … `model.commit_operation`, и весь результат отменится одним Ctrl+Z. Второй параметр `true` отключает обновление интерфейса на время работы, так быстрее. Если случилась ошибка, вызовите `model.abort_operation`.

## Скрипт 1. Коробка 600×400×300 мм

Скопируйте код целиком в нижнее поле консоли и нажмите Enter.

```ruby
model = Sketchup.active_model
ents  = model.active_entities

model.start_operation('Коробка', true)
group = ents.add_group                       # рисуем внутри группы, чтобы не слиплось с моделью
face  = group.entities.add_face(
  [0, 0, 0], [600.mm, 0, 0], [600.mm, 400.mm, 0], [0, 400.mm, 0]
)
face.reverse! if face.normal.z < 0           # грань на земле смотрит вниз — разворачиваем
face.pushpull(300.mm)                        # выдавливаем на 300 мм по нормали, то есть вверх
model.commit_operation
```

Что здесь происходит:

1. `add_face` строит прямоугольную грань по четырём точкам.
2. По документации грань, созданная на плоскости земли, всегда смотрит вниз, поэтому её разворачивают через `reverse!`.
3. `pushpull` выдавливает грань в сторону её нормали, как инструмент «Тяни/Толкай».

<!-- shot: настоящий скриншот, русский интерфейс SketchUp 2026–2027; окно SketchUp с консолью Ruby, в консоли код коробки из статьи, в модели — получившаяся коробка; консоль закреплена справа -->

## Скрипт 2. Столбики забора с шагом

Здесь цикл: один компонент «столбик» и девять его копий через каждые 2,5 м. Параметры вынесены наверх, поэтому их легко поменять и запустить скрипт снова.

```ruby
model = Sketchup.active_model
ents  = model.active_entities

size   = 80.mm     # сечение столбика 80×80
height = 1500.mm   # высота
step   = 2500.mm   # шаг между столбиками
count  = 9         # количество

model.start_operation('Столбики забора', true)
begin
  defn = model.definitions.add('Столбик 80x80')
  face = defn.entities.add_face([0, 0, 0], [size, 0, 0], [size, size, 0], [0, size, 0])
  face.reverse! if face.normal.z < 0
  face.pushpull(height)

  count.times do |i|
    point = Geom::Point3d.new(i * step, 0, 0)
    ents.add_instance(defn, Geom::Transformation.new(point))
  end
  model.commit_operation
rescue
  model.abort_operation                      # при ошибке откатываем всё
  raise
end
```

Все столбики — копии одного компонента. Если изменить один, изменятся все. Почему это удобно, разобрано в статье [группы и компоненты](/obuchenie/gruppy-i-komponenty/). Ctrl+Z удалит всю расстановку за одно нажатие.

## Полезные однострочники

```ruby
Sketchup.active_model.selection.length       # сколько объектов выделено

# список компонентов модели и сколько раз каждый использован
Sketchup.active_model.definitions.each { |d| puts "#{d.name}: #{d.count_used_instances}" unless d.group? || d.image? }

# габариты выделенного объекта в миллиметрах (X × Y × Z)
bb = Sketchup.active_model.selection.first.bounds
puts [bb.width, bb.height, bb.depth].map { |v| v.to_mm.round }.join(' × ')
```

## Как запустить скрипт из файла .rb

1. Сохраните код в текстовом редакторе (VS Code, Notepad++ и т. п.) в кодировке UTF-8, например как `C:/scripts/zabor.rb`.
2. В консоли выполните `load 'C:/scripts/zabor.rb'`. В пути используйте прямые слэши `/`. На macOS путь будет вида `load '/Users/имя/scripts/zabor.rb'`.
3. Исправили файл — снова выполните ту же команду: `load` каждый раз запускает файл заново.

Файлы .rb из папки Plugins SketchUp запускает автоматически при каждом старте, так и работают плагины. Для разовых скриптов это не нужно. Если же скрипт вырос в инструмент для коллег, его упаковывают в расширение .rbz, которое ставится как обычный плагин (см. [как установить плагин в SketchUp](/plaginy/kak-ustanovit-plagin/)). Чтобы VS Code подсказывал методы SketchUp, у разработчика SketchUp на GitHub есть [заготовки API (ruby-api-stubs)](https://github.com/SketchUp/ruby-api-stubs) и [пример проекта для VS Code](https://github.com/SketchUp/sketchup-extension-vscode-project).

## Документация Ruby API

- **[ruby.sketchup.com](https://ruby.sketchup.com/)** — справочник по всем классам и методам: `Sketchup::Model`, `Sketchup::Entities`, `Sketchup::Face`, `Geom::Transformation` и другим. У каждого метода указано, с какой версии SketchUp он доступен.
- **[developer.sketchup.com](https://developer.sketchup.com/)** — центр разработчика с уроками. Официальные примеры кода лежат в репозитории [sketchup-ruby-api-tutorials](https://github.com/SketchUp/sketchup-ruby-api-tutorials).
- **[forums.sketchup.com](https://forums.sketchup.com/)** — форум, где есть раздел для разработчиков. Официальной техподдержки по Ruby API нет, поэтому вопросы задают там.

Что нового для скриптов в **SketchUp 2027**: встроенный Ruby обновлён с 3.2.2 до 3.4.9. Добавлены методы, например `Entities#add_copy` и `Entities#bounds`, а `UI.refresh_toolbars` объявлен устаревшим. Появился и API процедур, класс `Sketchup::Procedure`, — что это за процедуры, рассказано в статье [Процедуры в SketchUp 2027](/sketchup-2027/procedury/). Скрипт с новыми методами не заработает в старых версиях. Остальные изменения — в статье [что нового в SketchUp 2027](/sketchup-2027/chto-novogo/).

## ИИ для SketchUp: как просить скрипт и как его проверять

ChatGPT, Claude и другие ассистенты неплохо пишут скрипты для SketchUp, если чётко поставить задачу. (Про встроенный в программу ИИ — AI Render и AI Assistant — отдельная статья [ИИ в SketchUp 2026–2027](/sketchup-2027/ii-v-sketchup/).) Шаблон запроса:

> Напиши скрипт для консоли Ruby SketchUp 2027 (Ruby 3.4). Задача: [что построить или посчитать]. Размеры в миллиметрах, используй `.mm`. Рисуй в `model.active_entities`, оберни всё в `start_operation` / `commit_operation`, а при ошибке вызывай `abort_operation`. Используй только методы официального Ruby API с ruby.sketchup.com, без сторонних библиотек, без работы с файлами и сетью. Добавь комментарии на русском.

Что добавить к запросу:

- что выделено в модели и в каком виде нужен результат (группа, компонент, текст в консоли);
- если скрипт упал, точный текст ошибки из консоли (например, `NoMethodError`) — ассистент обычно исправляет код с первого раза.

Как проверять код:

1. **Сверьте методы с документацией.** ИИ иногда выдумывает несуществующие методы, например `entities.add_box`: такого метода в API нет. Каждый незнакомый метод ищите на ruby.sketchup.com.
2. **Проверьте единицы.** Число без `.mm` — это дюймы.
3. **Запускайте сначала на пустой модели или копии файла.**

Техника безопасности:

- **Сохраните модель перед запуском.** Ctrl+Z спасёт, только если скрипт правильно использует `start_operation`.
- **Не запускайте код, который не понимаете**, особенно если в нём есть `File`, `FileUtils`, `Dir`, `system`, обратные кавычки, `IO.popen`, `Net::HTTP`, `URI.open` или `eval`. У скрипта в консоли те же права на компьютере, что и у самого SketchUp.
- **Не вставляйте код «из комментариев»** без проверки, даже если он обещает «ускорить SketchUp в 10 раз».

## Частые вопросы

### Где консоль Ruby в SketchUp 2027?

В меню **Extensions → Developer → Ruby Console**. В 2027 консоль можно закрепить в интерфейсе рядом с моделью на Windows и на macOS.

### Почему скрипт построил огромный объект?

Скорее всего, размеры указаны без `.mm`: API считает голые числа дюймами. `600` — это 600 дюймов, а `600.mm` — 600 миллиметров.

### Можно ли писать скрипты для SketchUp на Python?

Встроенный язык SketchUp — Ruby, поэтому консоль и API работают на Ruby. Если вы знаете Python, Ruby освоите быстро, а ИИ-ассистент поможет перевести логику.

### Работают ли скрипты в SketchUp Free или на iPad?

Нет. Консоль Ruby и Ruby API есть только в настольной версии SketchUp для Windows и macOS. Остальные ограничения бесплатной веб-версии собраны в статье [SketchUp Free](/voprosy/sketchup-free/), а что умеет iPad-версия — в статье [«SketchUp на планшете»](/voprosy/sketchup-na-planshete/).

### Как отменить то, что сделал скрипт?

Если код обёрнут в `start_operation` / `commit_operation`, хватит одного Ctrl+Z. Если нет, каждое действие скрипта придётся отменять отдельно. Поэтому сохраняйте модель перед запуском.
