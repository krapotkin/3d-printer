"""
Корпуса и коробки для 3D-печати.

Использование:
    from models.box import create
    result = create(width=100, depth=60, height=40, ...)
"""

import cadquery as cq


def create(
    width: float = 100,
    depth: float = 60,
    height: float = 40,
    wall_thickness: float = 2.4,
    bottom_thickness: float = 3,
    hole_size: str = "M3",
) -> cq.Workplane:
    """
    Создать корпус (дно + 4 стенки) — герметичный для 3D-печати.

    Args:
        width: Ширина (мм)
        depth: Глубина (мм)
        height: Полная высота (мм)
        wall_thickness: Толщина стенок (мм)
        bottom_thickness: Толщина дна (мм)
        hole_size: Размер крепежных отверстий

    Returns:
        Корпус
    """
    # Используем подход: внешний блок - внутренний блок
    outer = cq.Workplane("XY").box(width, depth, height)

    # Внутренний вырез (не трогаем дно)
    inner_w = width - 2 * wall_thickness
    inner_d = depth - 2 * wall_thickness
    inner_h = height - bottom_thickness

    # Смещаем вверх так, чтобы дно осталось
    inner = cq.Workplane("XY").box(inner_w, inner_d, inner_h).translate(
        (0, 0, bottom_thickness - height / 2 + inner_h / 2)
    )

    box = outer.cut(inner)

    # Крепежные отверстия в дне
    drill_r = {"M2": 1.05, "M3": 1.55, "M4": 2.05, "M5": 2.55, "M6": 3.05}.get(hole_size, 1.55)
    margin = 12
    for x, y in [
        (-width / 2 + margin, -depth / 2 + margin),
        (width / 2 - margin, -depth / 2 + margin),
        (-width / 2 + margin, depth / 2 - margin),
        (width / 2 - margin, depth / 2 - margin),
    ]:
        h = cq.Workplane("XY").circle(drill_r).extrude(bottom_thickness + 2).translate((x, y, -1))
        box = box.cut(h)

    return box


def lid(
    width: float = 100,
    depth: float = 60,
    thickness: float = 3,
    wall_thickness: float = 2.4,
) -> cq.Workplane:
    """
    Крышка для корпуса.

    Args:
        width: Ширина (совпадает с корпусом)
        depth: Глубина (совпадает с корпусом)
        thickness: Толщина крышки (мм)
        wall_thickness: Толщина стенок корпуса

    Returns:
        Крышка с ободом
    """
    gap = 0.3
    lid_w = width - gap * 2 - 2 * wall_thickness
    lid_d = depth - gap * 2 - 2 * wall_thickness

    # Основная пластина крышки
    lid = cq.Workplane("XY").box(lid_w, lid_d, thickness)

    # Обод (flange) для посадки
    flange_w = lid_w + wall_thickness
    flange_d = lid_d + wall_thickness
    flange = cq.Workplane("XY").box(flange_w, flange_d, 1.2)
    lid = lid.union(flange.translate((0, 0, thickness / 2 - 0.6)))

    return lid


def simple_box(
    width: float = 80,
    depth: float = 50,
    height: float = 30,
    wall_thickness: float = 2.4,
) -> cq.Workplane:
    """Простая коробка через вычитание (shell)."""
    outer = cq.Workplane("XY").box(width, depth, height)
    inner_w = width - 2 * wall_thickness
    inner_d = depth - 2 * wall_thickness
    inner_h = height - wall_thickness

    inner = cq.Workplane("XY").box(inner_w, inner_d, inner_h).translate(
        (0, 0, wall_thickness - height / 2 + inner_h / 2)
    )

    return outer.cut(inner)
