"""
Кронштейны для 3D-печати.

Использование:
    from models.bracket import create
    result = create(width=80, height=60, thickness=4, ...)
"""

import cadquery as cq


def create(
    width: float = 80,
    height: float = 60,
    thickness: float = 4,
    wall_height: float = 25,
    wall_thickness: float = 4,
    hole_size: str = "M3",
    hole_positions: str = "corners",
    fillet_radius: float = 1.5,
    rib_width: float = 15,
) -> cq.Workplane:
    """
    Создать L-образный кронштейн.

    Args:
        width: Ширина пластины (мм)
        height: Глубина пластины (мм)
        thickness: Толщина пластины (мм)
        wall_height: Высота боковой стенки (мм)
        wall_thickness: Толщина стенки (мм)
        hole_size: Размер крепежа (M2, M3, M4, M5, M6)
        hole_positions: "corners" | "center" | "edge"
        fillet_radius: Радиус скругления углов (мм)
        rib_width: Ширина ребра жёсткости (мм)

    Returns:
        CadQuery Workplane с готовой геометрией
    """
    hole_table = {
        "M2": {"drill": 2.1},
        "M3": {"drill": 3.1},
        "M4": {"drill": 4.1},
        "M5": {"drill": 5.1},
        "M6": {"drill": 6.1},
    }
    hole = hole_table.get(hole_size, hole_table["M3"])
    drill_r = hole["drill"] / 2

    # Создаём профиль кронштейна (вид сбоку) и вращаем
    # L-профиль: пластина + стенка
    half_w = width / 2

    # Пластина
    plate = cq.Workplane("XY").box(width, height, thickness)

    # Боковая стенка
    wall = cq.Workplane("XY").box(
        width - 10, wall_thickness, wall_height
    ).translate((0, -height / 2 + wall_thickness / 2, thickness / 2 + wall_height / 2))

    bracket = plate.union(wall)

    # Отверстия
    offset_x = width / 4
    offset_y = height / 3

    if hole_positions == "corners":
        positions = [
            (-offset_x, -offset_y),
            (offset_x, -offset_y),
            (-offset_x, offset_y),
            (offset_x, offset_y),
        ]
    elif hole_positions == "center":
        positions = [(0, 0)]
    elif hole_positions == "edge":
        positions = [(-offset_x, 0), (offset_x, 0)]
    else:
        positions = [(-offset_x, -offset_y), (offset_x, -offset_y)]

    for x, y in positions:
        h = cq.Workplane("XY").circle(drill_r).extrude(thickness + wall_height + 2).translate((x, y, -1))
        bracket = bracket.cut(h)

    # Ребро жёсткости
    if rib_width > 0:
        rib = cq.Workplane("XY").box(
            width - 20, rib_width, thickness + 0.5
        ).translate((0, -height / 2 + wall_thickness + rib_width / 2 + 3, 0))
        bracket = bracket.union(rib)

    return bracket


def simple(
    width: float = 60,
    height: float = 40,
    thickness: float = 3,
    hole_size: str = "M3",
) -> cq.Workplane:
    """Простая пластина с отверстиями."""
    plate = cq.Workplane("XY").box(width, height, thickness)

    drill_r = {"M2": 1.05, "M3": 1.55, "M4": 2.05, "M5": 2.55, "M6": 3.05}.get(hole_size, 1.55)

    for x, y in [(-width/4, -height/4), (width/4, -height/4), (-width/4, height/4), (width/4, height/4)]:
        h = cq.Workplane("XY").circle(drill_r).extrude(thickness + 2).translate((x, y, -1))
        plate = plate.cut(h)

    return plate


def double_sided(
    width: float = 80,
    height: float = 60,
    thickness: float = 4,
    wall_height: float = 25,
    wall_thickness: float = 4,
    hole_size: str = "M3",
) -> cq.Workplane:
    """Двусторонний кронштейн (стенки с обеих сторон)."""
    plate = cq.Workplane("XY").box(width, height, thickness)

    back_wall = cq.Workplane("XY").box(width - 10, wall_thickness, wall_height).translate(
        (0, -height / 2 + wall_thickness / 2, thickness / 2 + wall_height / 2)
    )
    front_wall = cq.Workplane("XY").box(width - 10, wall_thickness, wall_height).translate(
        (0, height / 2 - wall_thickness / 2, thickness / 2 + wall_height / 2)
    )

    bracket = plate.union(back_wall).union(front_wall)

    drill_r = {"M2": 1.05, "M3": 1.55, "M4": 2.05, "M5": 2.55, "M6": 3.05}.get(hole_size, 1.55)
    for x, y in [(-width / 4, -height / 4), (width / 4, -height / 4), (-width / 4, height / 4), (width / 4, height / 4)]:
        h = cq.Workplane("XY").circle(drill_r).extrude(thickness + 2).translate((x, y, -1))
        bracket = bracket.cut(h)

    return bracket
