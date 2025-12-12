from __future__ import annotations
from typing import TYPE_CHECKING, Optional
import copy

if TYPE_CHECKING:
    from .box_stack_value import BoxStackValue
    from .placement import Placement


class Point:
    """
    Point as in a coordinate set + limits; essential a free space for placing a box.
    """

    def __init__(self, min_x: int, min_y: int, min_z: int, max_x: int, max_y: int, max_z: int):
        self.min_x = min_x
        self.min_y = min_y
        self.min_z = min_z
        self.max_x = max_x
        self.max_y = max_y
        self.max_z = max_z

        self.dx = max_x - min_x + 1
        self.dy = max_y - min_y + 1
        self.dz = max_z - min_z + 1

        self._calculate_area()
        self._calculate_volume()

        self.index = -1

    def _calculate_area(self):
        self.area = self.dx * self.dy

    def _calculate_volume(self):
        self.volume = self.dz * self.dy * self.dx

    def set_max_z(self, max_z: int):
        if max_z < 0:
            raise RuntimeError(f"Cannot set max z to {max_z} for {self.min_x}x{self.min_y}x{self.min_z}")
        self.max_z = max_z
        self.dz = max_z - self.min_z + 1
        self._calculate_volume()

    def set_max_x(self, max_x: int):
        if max_x < 0:
            raise RuntimeError(f"Cannot set max x to {max_x} for {self.min_x}x{self.min_y}")
        self.max_x = max_x
        self.dx = max_x - self.min_x + 1
        self._calculate_area()
        self._calculate_volume()

    def set_max_y(self, max_y: int):
        if max_y < 0:
            raise RuntimeError(f"Cannot set max y to {max_y} for {self.min_x}x{self.min_y}")
        self.max_y = max_y
        self.dy = max_y - self.min_y + 1
        self._calculate_area()
        self._calculate_volume()

    def is_within(self, dx: int, dy: int, dz: int) -> bool:
        return dx <= self.dx and dy <= self.dy and dz <= self.dz

    def get_dx(self) -> int:
        return self.dx

    def get_dy(self) -> int:
        return self.dy

    def get_dz(self) -> int:
        return self.dz

    def get_max_z(self) -> int:
        return self.max_z

    def get_min_z(self) -> int:
        return self.min_z

    def get_min_x(self) -> int:
        return self.min_x

    def get_min_y(self) -> int:
        return self.min_y

    def get_max_y(self) -> int:
        return self.max_y

    def get_max_x(self) -> int:
        return self.max_x

    def get_area(self) -> int:
        return self.area

    def get_volume(self) -> int:
        return self.volume

    def set_index(self, index: int):
        self.index = index

    def get_index(self) -> int:
        return self.index

    def intersects_placement(self, p: 'Placement') -> bool:
        return not (
            p.get_absolute_end_x() < self.min_x or
            p.get_absolute_x() > self.max_x or
            p.get_absolute_end_y() < self.min_y or
            p.get_absolute_y() > self.max_y or
            p.get_absolute_end_z() < self.min_z or
            p.get_absolute_z() > self.max_z
        )

    def intersects_point(self, point: 'Point') -> bool:
        return not (
            point.get_max_x() < self.min_x or
            point.get_min_x() > self.max_x or
            point.get_max_y() < self.min_y or
            point.get_min_y() > self.max_y or
            point.get_max_z() < self.min_z or
            point.get_min_z() > self.max_z
        )

    def shadowed_x(self, min_val: int, max_val: int) -> bool:
        return self.min_x < min_val and self.max_x > max_val

    def shadowed_y(self, min_val: int, max_val: int) -> bool:
        return self.min_y < min_val and self.max_y > max_val

    def shadowed_z(self, min_val: int, max_val: int) -> bool:
        return self.min_z < min_val and self.max_z > max_val

    def shadows_or_swallows_x(self, min_val: int, max_val: int) -> bool:
        return self.min_x < max_val and self.max_x > min_val

    def is_shadowed_or_swallowed_by_y(self, min_val: int, max_val: int) -> bool:
        return self.min_y < max_val and self.max_y > min_val

    def is_shadowed_or_swallowed_z(self, min_val: int, max_val: int) -> bool:
        return self.min_z < max_val and self.max_z > min_val

    def swallows_min_y(self, min_val: int, max_val: int) -> bool:
        return min_val <= self.min_y <= max_val

    def swallows_min_x(self, min_val: int, max_val: int) -> bool:
        return min_val <= self.min_x <= max_val

    def swallows_min_z(self, min_val: int, max_val: int) -> bool:
        return min_val <= self.min_z <= max_val

    def clone_with_max(self, max_x: int, max_y: int, max_z: int) -> 'Point':
        p = Point(self.min_x, self.min_y, self.min_z, max_x, max_y, max_z)
        p.index = self.index
        return p

    def contains_in_yz_plane(self, point: 'Point') -> bool:
        if point.get_min_x() == self.min_x:
            return point.swallows_min_y(self.min_y, self.max_y) and point.swallows_min_z(self.min_z, self.max_z)
        return False

    def contains_in_xy_plane(self, point: 'Point') -> bool:
        if point.get_min_z() == self.min_z:
            return point.swallows_min_y(self.min_y, self.max_y) and point.swallows_min_x(self.min_x, self.max_x)
        return False

    def contains_in_xz_plane(self, point: 'Point') -> bool:
        if point.get_min_y() == self.min_y:
            return point.swallows_min_z(self.min_z, self.max_z) and point.swallows_min_x(self.min_x, self.max_x)
        return False

    def is_in_xz_plane(self, placement: 'Placement') -> bool:
        if placement.get_absolute_y() == self.min_y:
            return self.fits_in_xz_plane(placement)
        return False

    def is_in_xy_plane(self, placement: 'Placement') -> bool:
        if placement.get_absolute_z() == self.min_z:
            return self.fits_in_xy_plane(placement)
        return False

    def is_in_yz_plane(self, placement: 'Placement') -> bool:
        if placement.get_absolute_x() == self.min_x:
            return self.fits_in_yz_plane(placement)
        return False

    def fits_in_xz_plane(self, placement: 'Placement') -> bool:
        return (self.swallows_min_z(placement.get_absolute_z(), placement.get_absolute_end_z()) and
                self.swallows_min_x(placement.get_absolute_x(), placement.get_absolute_end_x()))

    def fits_in_xy_plane(self, placement: 'Placement') -> bool:
        return (self.swallows_min_y(placement.get_absolute_y(), placement.get_absolute_end_y()) and
                self.swallows_min_x(placement.get_absolute_x(), placement.get_absolute_end_x()))

    def fits_in_yz_plane(self, placement: 'Placement') -> bool:
        return (self.swallows_min_z(placement.get_absolute_z(), placement.get_absolute_end_z()) and
                self.swallows_min_y(placement.get_absolute_y(), placement.get_absolute_end_y()))

    def fits_3d(self, stack_value: 'BoxStackValue') -> bool:
        return not (stack_value.get_dx() > self.dx or
                    stack_value.get_dy() > self.dy or
                    stack_value.get_dz() > self.dz)

    def is_max(self, existing: 'Point') -> bool:
        return (self.max_y == existing.get_max_y() and
                self.max_x == existing.get_max_x() and
                self.max_z == existing.get_max_z())

    def eclipses(self, point: 'Point') -> bool:
        return (self.min_x <= point.get_min_x() and
                point.get_max_x() <= self.max_x and
                self.min_y <= point.get_min_y() and
                point.get_max_y() <= self.max_y and
                self.min_z <= point.get_min_z() and
                point.get_max_z() <= self.max_z)

    def eclipses_x(self, point: 'Point') -> bool:
        return self.min_x <= point.get_min_x() and point.get_max_x() <= self.max_x

    def eclipses_y(self, point: 'Point') -> bool:
        return self.min_y <= point.get_min_y() and point.get_max_y() <= self.max_y

    def eclipses_z(self, point: 'Point') -> bool:
        return self.min_z <= point.get_min_z() and point.get_max_z() <= self.max_z

    def eclipses_constrained_x(self, point: 'Point', max_x: int) -> bool:
        return (self.min_x <= point.get_min_x() and max_x <= self.max_x and
                self.eclipses_y(point) and self.eclipses_z(point))

    def eclipses_constrained_y(self, point: 'Point', max_y: int) -> bool:
        return (self.min_y <= point.get_min_y() and max_y <= self.max_y and
                self.eclipses_x(point) and self.eclipses_z(point))

    def eclipses_constrained_z(self, point: 'Point', max_z: int) -> bool:
        return (self.min_z <= point.get_min_z() and max_z <= self.max_z and
                self.eclipses_x(point) and self.eclipses_y(point))

    def eclipses_moved_x(self, point: 'Point', x: int) -> bool:
        return (self.min_x <= x and point.get_max_x() <= self.max_x and
                self.eclipses_y(point) and self.eclipses_z(point))

    def eclipses_moved_y(self, point: 'Point', y: int) -> bool:
        return (self.min_y <= y and point.get_max_y() <= self.max_y and
                self.eclipses_x(point) and self.eclipses_z(point))

    def eclipses_moved_z(self, point: 'Point', z: int) -> bool:
        return (self.min_z <= z and point.get_max_z() <= self.max_z and
                self.eclipses_x(point) and self.eclipses_y(point))

    def get_volume_at_z(self, zz: int) -> int:
        return self.dx * self.dy * (self.max_z - zz + 1)

    def get_volume_at_max_z(self, max_z: int) -> int:
        return self.dx * self.dy * (max_z - self.min_z + 1)

    def get_area_at_x(self, xx: int) -> int:
        return self.dy * (self.max_x - xx + 1)

    def get_area_at_y(self, yy: int) -> int:
        return self.dx * (self.max_y - yy + 1)

    def get_area_at_max_x(self, max_x: int) -> int:
        return self.dy * (max_x - self.min_x + 1)

    def get_area_at_max_y(self, max_y: int) -> int:
        return self.dx * (max_y - self.min_y + 1)

    def __str__(self) -> str:
        return f"{self.__class__.__name__} [{self.min_x}x{self.min_y}x{self.min_z} {self.max_x}x{self.max_y}x{self.max_z}]"

    def __repr__(self) -> str:
        return self.__str__()

    def __eq__(self, other) -> bool:
        if self is other:
            return True
        if not isinstance(other, Point):
            return False
        return (self.max_x == other.max_x and self.max_y == other.max_y and
                self.max_z == other.max_z and self.min_x == other.min_x and
                self.min_y == other.min_y and self.min_z == other.min_z)

    def __hash__(self) -> int:
        return hash((self.max_x, self.max_y, self.max_z, self.min_x, self.min_y, self.min_z))

    def clone(self) -> 'Point':
        return copy.deepcopy(self)


# Comparators
def x_comparator(o1: Point, o2: Point) -> int:
    if o1.min_x < o2.min_x:
        return -1
    elif o1.min_x != o2.min_x:
        return 1
    return (o2.max_x > o1.max_x) - (o2.max_x < o1.max_x)


def y_comparator(o1: Point, o2: Point) -> int:
    if o1.min_y < o2.min_y:
        return -1
    elif o1.min_y != o2.min_y:
        return 1
    return (o2.max_y > o1.max_y) - (o2.max_y < o1.max_y)


def z_comparator(o1: Point, o2: Point) -> int:
    if o1.min_z < o2.min_z:
        return -1
    elif o1.min_z != o2.min_z:
        return 1
    return (o2.max_z > o1.max_z) - (o2.max_z < o1.max_z)


def comparator_x_then_y_then_z(o1: Point, o2: Point) -> int:
    if o1.min_x < o2.min_x:
        return -1
    elif o1.min_x != o2.min_x:
        return 1

    if o1.min_y < o2.min_y:
        return -1
    elif o1.min_y != o2.min_y:
        return 1

    if o1.min_z < o2.min_z:
        return -1
    elif o1.min_z != o2.min_z:
        return 1

    if o1.max_x < o2.max_x:
        return -1
    elif o1.max_x != o2.max_x:
        return 1

    if o1.max_y < o2.max_y:
        return -1
    elif o1.max_y != o2.max_y:
        return 1

    return (o1.max_z > o2.max_z) - (o1.max_z < o2.max_z)

