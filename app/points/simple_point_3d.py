from __future__ import annotations
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..models.placement import Placement

from ..models.point import Point


class SimplePoint3D(Point):
    """Simple 3D point extending the base Point class."""

    def __init__(self, min_x: int, min_y: int, min_z: int, max_x: int, max_y: int, max_z: int):
        super().__init__(min_x, min_y, min_z, max_x, max_y, max_z)

    def move_x(self, xx: int, placement: Optional['Placement'] = None) -> 'SimplePoint3D':
        """Move point in X direction."""
        return SimplePoint3D(xx, self.min_y, self.min_z, self.max_x, self.max_y, self.max_z)

    def move_y(self, yy: int, placement: Optional['Placement'] = None) -> 'SimplePoint3D':
        """Move point in Y direction."""
        return SimplePoint3D(self.min_x, yy, self.min_z, self.max_x, self.max_y, self.max_z)

    def move_z(self, zz: int, placement: Optional['Placement'] = None) -> 'SimplePoint3D':
        """Move point in Z direction."""
        return SimplePoint3D(self.min_x, self.min_y, zz, self.max_x, self.max_y, self.max_z)

    def is_supported_xy_plane(self, end_x: int = -1, end_y: int = -1) -> bool:
        """Check if supported on XY plane (bottom)."""
        return self.min_z == 0

    def is_supported_xz_plane(self, end_x: int = -1, end_z: int = -1) -> bool:
        """Check if supported on XZ plane (front)."""
        return self.min_y == 0

    def is_supported_yz_plane(self, end_y: int = -1, end_z: int = -1) -> bool:
        """Check if supported on YZ plane (left)."""
        return self.min_x == 0

    def clone_point(self, max_x: int, max_y: int, max_z: int) -> 'SimplePoint3D':
        return SimplePoint3D(self.min_x, self.min_y, self.min_z, max_x, max_y, max_z)

    def clone(self) -> 'SimplePoint3D':
        return SimplePoint3D(self.min_x, self.min_y, self.min_z, self.max_x, self.max_y, self.max_z)

    @staticmethod
    def comparator_x_then_y_then_z(o1: 'SimplePoint3D', o2: 'SimplePoint3D') -> int:
        """Compare two points: X first, then Y, then Z."""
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

