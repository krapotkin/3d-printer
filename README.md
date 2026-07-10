# 3D Printer Model Generator

Генерация 3D-моделей для печати программно через Python. Описываете деталь словами — получаете готовый STL-файл.

## Что это

Инструмент для создания параметрических 3D-моделей (STL) без CAD-программ. На базе **CadQuery** (OpenCASCADE) и **trimesh** — всё работает headless, без GUI.

```
Ваше описание → Python-код → STL-файл → 3D-принтер
```

## Быстрый старт

### Через AI-агента (рекомендуется)

Просто опишите деталь:

> «Сделай кронштейн 100×80 мм с четырьмя отверстиями под M3 и стенкой 30 мм»

Агент сгенерирует модель, проверит герметичность и выдаст STL-файл.

### Через Python напрямую

```bash
# Перейти в проект
cd 3d-printer

# Активировать окружение (bash-скрипт)
source .venv
```

```python
import cadquery as cq
import trimesh

# Создать модель
result = cq.Workplane("XY").box(80, 60, 4)

# Экспортировать
cq.exporters.export(result, "output/part.stl")

# Проверить
mesh = trimesh.load_mesh("output/part.stl")
print(f"Герметичен: {mesh.is_watertight}")
print(f"Вес PLA: {mesh.volume * 1.24 / 1000:.1f} г")
```

---

## Библиотека моделей

Готовые параметрические шаблоны — не нужно писать с нуля.

### Кронштейны (`models.bracket`)

#### `create()` — L-образный кронштейн

```python
from models.bracket import create

result = create(
    width=80,           # ширина пластины, мм
    height=60,          # глубина пластины, мм
    thickness=4,        # толщина пластины, мм
    wall_height=25,     # высота боковой стенки, мм
    wall_thickness=4,   # толщина стенки, мм
    hole_size="M3",     # M2 / M3 / M4 / M5 / M6
    hole_positions="corners",  # corners / center / edge
    rib_width=15,       # ширина ребра жёсткости, мм
)
```

**Результат:** L-образный кронштейн с боковой стенкой, отверстиями под винты и ребром жёсткости.

#### `simple()` — пластина с отверстиями

```python
from models.bracket import simple

result = simple(
    width=60,           # ширина, мм
    height=40,          # высота, мм
    thickness=3,        # толщина, мм
    hole_size="M3",     # размер отверстий
)
```

**Результат:** Плоская пластина с крепежными отверстиями по углам.

#### `double_sided()` — двусторонний кронштейн

```python
from models.bracket import double_sided

result = double_sided(
    width=80,           # ширина, мм
    height=60,          # глубина, мм
    wall_height=25,     # высота стенок, мм
    wall_thickness=4,   # толщина стенок, мм
    hole_size="M3",
)
```

**Результат:** Кронштейн с боковыми стенками с обеих сторон пластины.

---

### Корпуса (`models.box`)

#### `create()` — корпус с дном и стенками

```python
from models.box import create

result = create(
    width=100,              # ширина, мм
    depth=60,               # глубина, мм
    height=40,              # высота, мм
    wall_thickness=2.4,     # толщина стенок, мм
    bottom_thickness=3,     # толщина дна, мм
    hole_size="M3",         # отверстия в дне
)
```

**Результат:** Коробка с дном и четырьмя стенками, крепежные отверстия в углах дна.

#### `lid()` — крышка с ободом

```python
from models.box import lid

result = lid(
    width=100,              # совпадает с корпусом
    depth=60,               # совпадает с корпусом
    thickness=3,            # толщина крышки, мм
    wall_thickness=2.4,     # толщина стенок корпуса
)
```

**Результат:** Крышка с ободом (flange), садится на корпус с зазором 0.3 мм.

#### `simple_box()` — простая коробка

```python
from models.box import simple_box

result = simple_box(
    width=80,               # ширина, мм
    depth=50,               # глубина, мм
    height=30,              # высота, мм
    wall_thickness=2.4,     # толщина стенок, мм
)
```

**Результат:** Полый параллелепипед (внешний блок минус внутренний).

---

### Адаптеры (`models.adapter`)

#### `create()` — переходники

```python
from models.adapter import create

# Хомут на стержень + пластина
result = create(
    adapter_type="rod-to-plate",
    rod_diameter=8,         # диаметр стержня, мм
    plate_thickness=3,      # толщина пластины, мм
    plate_width=30,         # ширина пластины, мм
    plate_height=20,        # высота пластины, мм
    hole_size="M3",
)

# Соединитель двух стержней
result = create(
    adapter_type="rod-coupler",
    rod_diameter=6,         # диаметр стержня, мм
)

# Втулка с резьбой
result = create(
    adapter_type="threaded-insert",
    rod_diameter=8,
    hole_size="M3",
)
```

#### `rod_mount()` — П-образный зажим

```python
from models.adapter import rod_mount

result = rod_mount(
    rod_diameter=10,        # диаметр стержня, мм
    mount_width=50,         # ширина основания, мм
    mount_depth=30,         # глубина основания, мм
    mount_thickness=4,      # толщина основания, мм
    hole_size="M3",
)
```

**Результат:** Кронштейн с П-образным зажимом для круглого стержня.

---

### Шестерни и механизмы (`models.gear`)

#### `create()` — цилиндрическая шестерня

```python
from models.gear import create

result = create(
    teeth=20,               # количество зубьев (мин. 8)
    module=1.0,             # модуль зуба: 0.5, 0.8, 1, 1.5, 2
    thickness=5,            # толщина, мм
    bore_diameter=5,        # диаметр центрального отверстия, мм
    pressure_angle=20,      # угол профиля зуба, градусы
)
```

**Результат:** Шестерня с заданным количеством зубьев и модулем.

#### `pulley()` — шкив для ременного привода

```python
from models.gear import pulley

result = pulley(
    outer_diameter=30,      # внешний диаметр, мм
    groove_count=1,         # количество канавок
    thickness=8,            # толщина, мм
    bore_diameter=6,        # диаметр отверстия, мм
    groove_depth=1.5,       # глубина канавки, мм
    groove_width=3,         # ширина канавки, мм
)
```

**Результат:** Шкив с канавкой(ами) для ремня.

#### `washer()` — шайба / втулка

```python
from models.gear import washer

result = washer(
    outer_diameter=20,      # внешний диаметр, мм
    inner_diameter=5,       # внутренний диаметр, мм
    thickness=2,            # толщина, мм
)
```

---

## Валидация моделей

Каждая сгенерированная модель проходит автоматическую проверку:

```python
import trimesh

mesh = trimesh.load_mesh("output/part.stl")

# Обязательные проверки
print(f"Герметичность (water-tight): {mesh.is_watertight}")  # должно быть True
print(f"Количество граней: {len(mesh.faces)}")
print(f"Объём: {mesh.volume:.1f} мм³")
print(f"Вес PLA (ρ=1.24): {mesh.volume * 1.24 / 1000:.2f} г")
print(f"Границы (bbox): {mesh.bounds}")
```

**Модель готова к печати, если `is_watertight == True`.**

---

## Рекомендации по 3D-печати

| Параметр | Значение | Примечание |
|---|---|---|
| Мин. толщина стенки | 1.2 мм | 1 периметр |
| Рекомендуемая толщина | 2.4 мм | 2 периметра, надёжнее |
| Зазор подвижных частей | 0.2–0.3 мм | зависит от принтера |
| Мин. радиус скругления | 1 мм | улучшает качество |
| Overhang без поддержек | ≤ 45° | выше — нужны поддержки |
| Крепёж M3 | отверстие 3.1 мм | стандарт для 3D-печати |
| Крепёж M4 | отверстие 4.1 мм | |
| Крепёж M5 | отверстие 5.1 мм | |

### Размеры крепежных отверстий

| Метрика | Диаметр сверления | Диаметр потайной опоры |
|---|---|---|
| M2 | 2.1 мм | — |
| M3 | 3.1 мм | 5.0 мм |
| M4 | 4.1 мм | 6.5 мм |
| M5 | 5.1 мм | 8.0 мм |
| M6 | 6.1 мм | 9.0 мм |

---

## Создание кастомных моделей

Для уникальных деталей пишется код на CadQuery:

```python
import cadquery as cq

# Базовые примитивы
box = cq.Workplane("XY").box(50, 30, 10)
cylinder = cq.Workplane("XY").circle(15).extrude(20)
sphere = cq.Workplane("XY").sphere(10)

# CSG-операции
part = box.union(cylinder)    # объединить
part = part.cut(cylinder)     # вычесть
part = part.intersect(box)    # пересечение

# Отверстия
hole = cq.Workplane("XY").circle(2).extrude(15).translate((10, 5, 0))
part = part.cut(hole)

# Экспорт
cq.exporters.export(part, "output/custom.stl")
```

### Основные операции CadQuery

| Операция | Код | Описание |
|---|---|---|
| Блок | `.box(w, h, d)` | Параллелепипед |
| Цилиндр | `.circle(r).extrude(h)` | Цилиндр высотой h |
| Сфера | `.sphere(r)` | Сфера радиуса r |
| Объединить | `a.union(b)` | A + B |
| Вычесть | `a.cut(b)` | A − B |
| Пересечение | `a.intersect(b)` | A ∩ B |
| Скругление | `.edges(sel).fillet(r)` | Fillet радиуса r |
| Фаска | `.edges(sel).chamfer(d)` | Фаска размера d |
| Поворот | `.rotate(a1, a2, angle)` | Поворот вокруг оси |
| Смещение | `.translate((x, y, z))` | Перемещение |

---

## Структура проекта

```
3d-printer/
├── models/                    # Библиотека моделей
│   ├── __init__.py            # Экспорт всех модулей
│   ├── bracket.py             # Кронштейны (3 функции)
│   ├── box.py                 # Корпуса (3 функции)
│   ├── adapter.py             # Адаптеры (2 функции)
│   └── gear.py                # Шестерни (3 функции)
├── output/                    # Сгенерированные STL-файлы
├── scripts/                   # Скрипты
├── .venv                      # Активация venv (bash)
├── INSTALL.md                 # Установка с нуля
├── README.md                  # Этот файл
└── AGENTS.md                  # Контекст для AI-агента
```

---

## Примеры использования

### Пример 1: Кронштейн для Raspberry Pi

```python
from models.bracket import create

# Двухсторонний кронштейн под Raspberry Pi
bracket = create(
    width=90,
    height=65,
    thickness=3,
    wall_height=20,
    wall_thickness=3,
    hole_size="M3",
    hole_positions="corners",
    rib_width=12,
)
```

### Пример 2: Корпус для электроники

```python
from models.box import create, lid

# Корпус 120×80×50 мм
box = create(width=120, depth=80, height=50, wall_thickness=2.4)
cover = lid(width=120, depth=80, thickness=3, wall_thickness=2.4)
```

### Пример 3: Адаптер для стержня 8 мм

```python
from models.adapter import rod_mount

# Зажим для стержня d8 с пластиной 60×40
mount = rod_mount(
    rod_diameter=8,
    mount_width=60,
    mount_depth=40,
    mount_thickness=3,
    hole_size="M3",
)
```

### Пример 4: Шестерня для механизма

```python
from models.gear import create

# Шестерня 24 зуба, модуль 1.5
gear = create(teeth=24, module=1.5, thickness=6, bore_diameter=6)
```

---

## Требования к среде

- **ОС:** Linux (Ubuntu/Debian)
- **Python:** 3.11+
- **Память:** ~500 МБ для зависимостей
- **Диск:** ~300 МБ для пакетов
- **GPU:** не требуется (headless)
- **GUI:** не требуется
