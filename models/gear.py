"""
Шестерни для 3D-печати.

Использование:
    from models.gear import create
    result = create(teeth=20, module=1, ...)
"""

import cadquery as cq
import math


def create(
    teeth: int = 20,
    module: float = 1.0,
    thickness: float = 5,
    bore_diameter: float = 5,
    pressure_angle: float = 20,
) -> cq.Workplane:
    """
    Создать цилиндрическую шестерню (через полярный профиль + sweep).

    Args:
        teeth: Количество зубьев (минимум 8)
        module: Модуль зуба (мм). Стандарт: 0.5, 0.8, 1, 1.5, 2
        thickness: Толщина шестерни (мм)
        bore_diameter: Диаметр центрального отверстия (мм)
        pressure_angle: Угол профиля зуба (градусы, стандарт 20°)

    Returns:
        CadQuery Workplane с шестерней
    """
    teeth = max(teeth, 8)

    # Расчёт диаметров
    pitch_diameter = module * teeth
    addendum = module
    dedendum = 1.25 * module
    outer_diameter = pitch_diameter + 2 * addendum
    root_diameter = pitch_diameter - 2 * dedendum

    outer_r = outer_diameter / 2
    root_r = root_diameter / 2
    pitch_r = pitch_diameter / 2

    # Создаём зуб как профиль в полярных координатах
    # Используем Wire + sweep по кругу
    tooth_angle = 360.0 / teeth

    # Профиль одного зуба (в XZ плоскости, X = радиальное направление)
    # Точка 1: корень, левая сторона
    # Точка 2: вершина, левая сторона
    # Точка 3: вершина, правая сторона
    # Точка 4: корень, правая сторона

    half_tooth_angle = math.radians(tooth_angle * 0.35)
    half_space_angle = math.radians(tooth_angle * 0.5)

    # Упрощённый профиль зуба (прямоугольный)
    pts = [
        cq.Vector(root_r, 0, -thickness / 2),
        cq.Vector(outer_r, 0, -thickness / 2),
        cq.Vector(outer_r, 0, thickness / 2),
        cq.Vector(root_r, 0, thickness / 2),
        cq.Vector(root_r, 0, -thickness / 2),
    ]

    # Создаём шестерню через Wire + rotate
    # Базовый диск
    gear = cq.Workplane("XY").circle(root_r).extrude(thickness)

    # Добавляем каждый зуб
    for i in range(teeth):
        angle = i * tooth_angle

        # Зуб — прямоугольник в радиальном направлении
        tooth_width = math.tan(half_tooth_angle) * pitch_r * 2
        tooth_height = outer_r - root_r

        tooth = cq.Workplane("XZ").rect(tooth_width, tooth_height).extrude(thickness).translate(
            (pitch_r, 0, 0)
        )

        # Поворачиваем зуб на нужный угол вокруг Z
        tooth = tooth.rotate((0, 0, 0), (0, 0, 1), angle)

        gear = gear.union(tooth)

    # Центральное отверстие
    if bore_diameter > 0:
        bore = cq.Workplane("XY").circle(bore_diameter / 2).extrude(thickness + 2).translate((0, 0, -1))
        gear = gear.cut(bore)

    return gear


def pulley(
    outer_diameter: float = 30,
    groove_count: int = 1,
    thickness: float = 8,
    bore_diameter: float = 6,
    groove_depth: float = 1.5,
    groove_width: float = 3,
) -> cq.Workplane:
    """
    Шкив для ременного привода.

    Args:
        outer_diameter: Внешний диаметр (мм)
        groove_count: Количество канавок
        thickness: Толщина (мм)
        bore_diameter: Диаметр отверстия (мм)
        groove_depth: Глубина канавки (мм)
        groove_width: Ширина канавки (мм)

    Returns:
        CadQuery Workplane
    """
    outer_r = outer_diameter / 2

    # Базовый диск
    pulley = cq.Workplane("XY").circle(outer_r).extrude(thickness)

    # Канавки
    if groove_count == 1:
        groove_positions = [thickness / 2]
    else:
        spacing = (thickness - 4) / (groove_count - 1) if groove_count > 1 else 0
        start = (thickness - (groove_count - 1) * spacing) / 2
        groove_positions = [start + i * spacing + groove_depth / 2 for i in range(groove_count)]

    for z_pos in groove_positions:
        groove_r = outer_r - groove_depth
        groove = cq.Workplane("XY").circle(groove_r).extrude(groove_depth + 0.5).translate(
            (0, 0, z_pos - groove_depth / 2)
        )
        pulley = pulley.cut(groove)

    # Центральное отверстие
    bore = cq.Workplane("XY").circle(bore_diameter / 2).extrude(thickness + 2).translate((0, 0, -1))
    pulley = pulley.cut(bore)

    return pulley


def washer(
    outer_diameter: float = 20,
    inner_diameter: float = 5,
    thickness: float = 2,
) -> cq.Workplane:
    """Шайба / втулка."""
    outer = cq.Workplane("XY").circle(outer_diameter / 2).extrude(thickness)
    inner = cq.Workplane("XY").circle(inner_diameter / 2).extrude(thickness + 2).translate((0, 0, -1))
    return outer.cut(inner)
