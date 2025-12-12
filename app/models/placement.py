from __future__ import annotations
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .box_stack_value import BoxStackValue
    from .point import Point
    from .box_item import BoxItem


class Placement:
    """Represents the placement of a box at a specific point in a container."""

    def __init__(self, stack_value: Optional['BoxStackValue'] = None, point: Optional['Point'] = None):
        self.stack_value = stack_value
        self.point = point

    def get_stack_value(self) -> Optional['BoxStackValue']:
        return self.stack_value

    def set_stack_value(self, stack_value: 'BoxStackValue'):
        self.stack_value = stack_value

    def get_point(self) -> Optional['Point']:
        return self.point

    def set_point(self, point: 'Point'):
        self.point = point

    def intersects(self, placement: 'Placement') -> bool:
        return self.intersects_x(placement) and self.intersects_y(placement) and self.intersects_z(placement)

    def intersects_y(self, placement: 'Placement') -> bool:
        start_y = self.point.get_min_y()
        end_y = start_y + self.stack_value.get_dy() - 1

        if start_y <= placement.get_absolute_y() <= end_y:
            return True

        return start_y <= placement.get_absolute_y() + placement.get_stack_value().get_dy() - 1 <= end_y

    def intersects_x(self, placement: 'Placement') -> bool:
        start_x = self.point.get_min_x()
        end_x = start_x + self.stack_value.get_dx() - 1

        if start_x <= placement.get_absolute_x() <= end_x:
            return True

        return start_x <= placement.get_absolute_x() + placement.get_stack_value().get_dx() - 1 <= end_x

    def intersects_z(self, placement: 'Placement') -> bool:
        start_z = self.point.get_min_z()
        end_z = start_z + self.stack_value.get_dz() - 1

        if start_z <= placement.get_absolute_z() <= end_z:
            return True

        return start_z <= placement.get_absolute_z() + placement.get_stack_value().get_dz() - 1 <= end_z

    def get_absolute_x(self) -> int:
        return self.point.get_min_x()

    def get_absolute_y(self) -> int:
        return self.point.get_min_y()

    def get_absolute_z(self) -> int:
        return self.point.get_min_z()

    def get_absolute_end_x(self) -> int:
        return self.point.get_min_x() + self.stack_value.get_dx() - 1

    def get_absolute_end_y(self) -> int:
        return self.point.get_min_y() + self.stack_value.get_dy() - 1

    def get_absolute_end_z(self) -> int:
        return self.point.get_min_z() + self.stack_value.get_dz() - 1

    def get_volume(self) -> int:
        return self.stack_value.get_box().get_volume()

    def intersects_2d(self, placement: 'Placement') -> bool:
        return not (
            placement.get_absolute_end_x() < self.point.get_min_x() or
            placement.get_absolute_x() > self.get_absolute_end_x() or
            placement.get_absolute_end_y() < self.point.get_min_y() or
            placement.get_absolute_y() > self.get_absolute_end_y()
        )

    def intersects_3d(self, placement: 'Placement') -> bool:
        return not (
            placement.get_absolute_end_x() < self.point.get_min_x() or
            placement.get_absolute_x() > self.get_absolute_end_x() or
            placement.get_absolute_end_y() < self.point.get_min_y() or
            placement.get_absolute_y() > placement.get_absolute_end_y() or
            placement.get_absolute_end_z() < self.point.get_min_z() or
            placement.get_absolute_z() > placement.get_absolute_end_z()
        )

    def get_weight(self) -> int:
        return self.stack_value.get_box().get_weight()

    def get_box_item(self) -> Optional['BoxItem']:
        return self.stack_value.get_box().get_box_item()

    def __str__(self) -> str:
        box_id = self.stack_value.get_box().get_id() if self.stack_value and self.stack_value.get_box() else "?"
        return (f"{box_id}[{self.point.get_min_x()}x{self.point.get_min_y()}x{self.point.get_min_z()} "
                f"{self.get_absolute_end_x()}x{self.get_absolute_end_y()}x{self.get_absolute_end_z()}]")

    def __repr__(self) -> str:
        return self.__str__()

