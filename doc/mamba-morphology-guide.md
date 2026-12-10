# Mamba Morphology. Дополнение к руководству Mamba Image

Эта редакция описывает четыре исправления из коммита `e26202d` и экспорт 32-битных изображений в TIFF, подготовленный для `2.1.0rc2`. В первоначальном wheel `2.1.0rc1` воспроизводятся прежние ошибки. Об устройстве изображений, сетках и базовых операторах см. [руководство Mamba Image](mamba-um/mamba-um.tex).

- [Выбор сетки для реконструкции и сегментации](#выбор-сетки-для-реконструкции-и-сегментации)
- [Загрузка цветных срезов в 3D-стек](#загрузка-цветных-срезов-в-3d-стек)
- [Запись старшего бита 32-битного изображения](#запись-старшего-бита-32-битного-изображения)
- [Экспорт uint32 в TIFF](#экспорт-uint32-в-tiff)
- [Масштаб, прокрутка и пауза демо в Windows](#масштаб-прокрутка-и-пауза-демо-в-windows)

## Выбор сетки для реконструкции и сегментации

Аргумент `grid` задаёт соседство пикселей. Это влияет на то, какие участки принадлежат одной связной области. В примере два светлых пикселя соприкасаются по диагонали. Маска отмечает первый из них. Результат во втором пикселе показывает, дошла ли до него реконструкция.

```python
import mamba

image = mamba.imageMb(64, 8, 8)
marker = mamba.imageMb(image, 1)
result = mamba.imageMb(image)
image.setPixel(255, (20, 4))
image.setPixel(255, (21, 5))
marker.setPixel(1, (20, 4))

mamba.maxPartialBuild(image, marker, result, grid=mamba.SQUARE)
assert result.getPixel((21, 5)) == 255
mamba.maxPartialBuild(image, marker, result, grid=mamba.HEXAGONAL)
assert result.getPixel((21, 5)) == 0
```

Переданная сетка используется и на заключительном шаге `maxPartialBuild` и `minPartialBuild`, в том числе в их 3D-вариантах `maxPartialBuild3D` и `minPartialBuild3D`. Без аргумента `grid` используется текущая сетка по умолчанию.

Для иерархической сегментации Бешера используйте одну и ту же сетку при построении взвешенного водораздела (`valuedWatershed`) и при вызове `waterfalls`. Функция `waterfalls` принимает изображение водораздела, заполняет выходное изображение и возвращает число уровней. Исправленная передача сетки в `hierarchy` и `hierarchicalLevel` важна также для `enhancedWaterfalls` и `segmentByP`. В `multiplePoints` выбранная сетка учитывается при поиске концов ветвей скелета.

## Загрузка цветных срезов в 3D-стек

Конструктор `image3DMb(path, 8, rgbfilter=(1, 0, 0))` берёт интенсивность красного канала каждого RGB-среза. Явное указание глубины 8 и её выбор по умолчанию дают одинаковый результат. При отсутствии `rgbfilter` сохраняется обычное преобразование RGB в яркость.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import mamba3D

with TemporaryDirectory() as folder:
    for z, color in enumerate([(100, 150, 200), (20, 80, 40)], start=1):
        Image.new("RGB", (64, 4), color).save(Path(folder) / f"{z}.png")
    red = mamba3D.image3DMb(folder, 8, rgbfilter=(1, 0, 0))
    assert [red.getPixel((0, 0, z)) for z in range(2)] == [100, 20]
```

Файлы с числовыми именами загружаются в порядке номеров. Первый срез в стеке имеет координату `z=0`.

## Запись старшего бита 32-битного изображения

`copyBitPlane(mask, 31, image)` записывает каждый пиксель бинарной маски в старший бит соответствующего 32-битного пикселя. Единица устанавливает бит, ноль сбрасывает его. Остальные 31 бит сохраняют свои значения.

```python
import mamba

image = mamba.imageMb(64, 2, 32)
mask = mamba.imageMb(image, 1)
image.setPixel(5, (0, 0))
mask.setPixel(1, (0, 0))
mamba.copyBitPlane(mask, 31, image)
assert image.getPixel((0, 0)) == 0x80000005
mask.reset()
mamba.copyBitPlane(mask, 31, image)
assert image.getPixel((0, 0)) == 5
```

В исправленном ядре C маска старшего бита вычисляется беззнаковым сдвигом. Вызов из Python сохраняет прежнюю сигнатуру.

## Экспорт uint32 в TIFF

Для передачи 32-битной карты меток в другую программу используйте `image.save("labels.tif")`. Расширения `.tif` и `.tiff` распознаются в любом регистре. Mamba записывает одноканальный TIFF с беззнаковыми целыми пикселями и размерами из `getSize()`. Палитра для глубины 32 игнорируется.

В этом примере сторонняя библиотека `tifffile` проверяет тип и читает четыре значения. Она нужна только для независимой проверки файла.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import mamba
import tifffile

image = mamba.imageMb(64, 2, 32)
values = [0, 2**31 - 1, 2**31, 2**32 - 1]
for x, value in enumerate(values):
    image.setPixel(value, (x, 1))

with TemporaryDirectory() as folder:
    path = Path(folder) / "labels.tif"
    image.save(path)
    pixels = tifffile.imread(path)
    assert pixels.dtype.name == "uint32"
    assert pixels[1, :4].tolist() == values
```

Для обработки средствами Pillow функция `Mamba2PIL(image)` возвращает изображение режима `I`. Все 32 бита сохраняются, но Pillow интерпретирует старший бит как знак. Например, `getpixel((3, 1))` вернёт `-1` для последней метки из примера. Вызов `Mamba2PIL(image).save(path)` запишет TIFF по правилам Pillow. При загрузке в 32-битное изображение Mamba и новый TIFF, и знаковый TIFF прежних версий восстанавливают исходные метки.

## Масштаб, прокрутка и пауза демо в Windows

- **Колесо мыши.** В окнах `dynamicThreshold`, `interactiveSegment` и `superpose` полный шаг колеса меняет масштаб. При исходных 100 % шаг вверх даёт 125 %, шаг вниз от исходных 100 % — 75 %. У текущей сборки есть ограничение: при сильном уменьшении полосы размером 256×8 высота может округлиться до нуля и перерисовка выдаст ошибку.
- **Переход к координатам.** Для изображения размером 512×256 вызов `image.show(zoom=4, at=(128, 128))` задаёт горизонтальную долю прокрутки ¼ и вертикальную ½. Видимая позиция зависит от размеров окна и доступного диапазона прокрутки.
- **Пауза в Mamba Shell.** Когда `Demo1()` выводит приглашение, Enter продолжает показ, а `q` и Enter завершают его. В этой редакции после первой паузы загрузка комплектного `demo.bmp` ещё может завершиться ошибкой для Windows-пути с обратными косыми чертами.
