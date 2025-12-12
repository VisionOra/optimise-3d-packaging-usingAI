from __future__ import annotations
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from .box import Box
    from .box_item import BoxItem
    from .box_item_group import BoxItemGroup
    from .box_stack_value import BoxStackValue

from .stack import Stack
from .placement import Placement


class ContainerBuilder:
    def __init__(self):
        self.empty_weight: int = -1
        self.stack: Optional[Stack] = None
        self.id: Optional[str] = None
        self.description: Optional[str] = None
        self.dx: int = -1  # width
        self.dy: int = -1  # depth
        self.dz: int = -1  # height
        self.max_load_weight: int = -1
        self.load_dx: int = -1  # x
        self.load_dy: int = -1  # y
        self.load_dz: int = -1  # z

    def with_size(self, dx: int, dy: int, dz: int) -> 'ContainerBuilder':
        self.dx = dx
        self.dy = dy
        self.dz = dz
        return self

    def with_max_load_weight(self, weight: int) -> 'ContainerBuilder':
        self.max_load_weight = weight
        return self

    def with_load_size(self, dx: int, dy: int, dz: int) -> 'ContainerBuilder':
        self.load_dx = dx
        self.load_dy = dy
        self.load_dz = dz
        return self

    def with_description(self, description: str) -> 'ContainerBuilder':
        self.description = description
        return self

    def with_id(self, id_str: str) -> 'ContainerBuilder':
        self.id = id_str
        return self

    def with_stack(self, stack: Stack) -> 'ContainerBuilder':
        self.stack = stack
        return self

    def with_empty_weight(self, empty_weight: int) -> 'ContainerBuilder':
        self.empty_weight = empty_weight
        return self

    def build(self) -> 'Container':
        if self.dx == -1:
            raise ValueError("Expected size (dx)")
        if self.dy == -1:
            raise ValueError("Expected size (dy)")
        if self.dz == -1:
            raise ValueError("Expected size (dz)")
        if self.max_load_weight == -1:
            raise ValueError("Expected max weight")
        
        if self.load_dx == -1:
            self.load_dx = self.dx
        if self.load_dy == -1:
            self.load_dy = self.dy
        if self.load_dz == -1:
            self.load_dz = self.dz
        if self.empty_weight == -1:
            self.empty_weight = 0
        if self.stack is None:
            self.stack = Stack()

        return Container(
            self.id, self.description, self.dx, self.dy, self.dz,
            self.empty_weight, self.load_dx, self.load_dy, self.load_dz,
            self.max_load_weight, self.stack
        )


class Container:
    """A 3D container to pack boxes into."""

    @staticmethod
    def new_builder() -> ContainerBuilder:
        return ContainerBuilder()

    def __init__(
        self,
        id_str: Optional[str],
        description: Optional[str],
        dx: int, dy: int, dz: int,
        empty_weight: int,
        load_dx: int, load_dy: int, load_dz: int,
        max_load_weight: int,
        stack: Stack
    ):
        self.id = id_str
        self.description = description

        self.load_dx = load_dx
        self.load_dy = load_dy
        self.load_dz = load_dz

        self.load_volume = load_dx * load_dy * load_dz

        self.empty_weight = empty_weight

        self.maximum_area = load_dx * load_dy

        self.max_load_volume = self.maximum_area * load_dz
        self.max_load_weight = max_load_weight

        self.dx = dx
        self.dy = dy
        self.dz = dz
        self.volume = dx * dy * dz

        self.stack = stack

    def get_description(self) -> Optional[str]:
        return self.description

    def get_id(self) -> Optional[str]:
        return self.id

    def get_weight(self) -> int:
        return self.empty_weight + self.stack.get_weight()

    def get_max_load_volume(self) -> int:
        return self.max_load_volume

    def get_max_load_weight(self) -> int:
        return self.max_load_weight

    def get_empty_weight(self) -> int:
        return self.empty_weight

    def get_max_weight(self) -> int:
        return self.empty_weight + self.max_load_weight

    def get_load_weight(self) -> int:
        return self.stack.get_weight()

    def get_volume(self) -> int:
        return self.volume

    def get_maximum_area(self) -> int:
        return self.maximum_area

    def get_load_volume(self) -> int:
        return self.stack.get_volume()

    def can_load_box(self, box: 'Box') -> bool:
        if box.get_volume() > self.max_load_volume:
            return False
        if box.get_weight() > self.max_load_weight:
            return False
        for stack_value in box.get_stack_values():
            if self.can_load_stack_value(stack_value):
                return True
        return False

    def can_load_box_item(self, box_item: 'BoxItem') -> bool:
        if box_item.get_volume() > self.max_load_volume:
            return False
        if box_item.get_weight() > self.max_load_weight:
            return False
        box = box_item.get_box()
        for stack_value in box.get_stack_values():
            if self.can_load_stack_value(stack_value):
                return True
        return False

    def can_load_stack_value(self, stack_value: 'BoxStackValue') -> bool:
        return (stack_value.get_dx() <= self.load_dx and
                stack_value.get_dy() <= self.load_dy and
                stack_value.get_dz() <= self.load_dz)

    def can_load_group(self, group: 'BoxItemGroup') -> bool:
        if group.get_volume() > self.max_load_volume:
            return False
        if group.get_weight() > self.max_load_weight:
            return False
        for box_item in group.get_items():
            box = box_item.get_box()
            if not self.can_load_box(box):
                return False
        return True

    def can_load_at_least_one_box(self, boxes: List['BoxItem']) -> bool:
        for box_item in boxes:
            box = box_item.get_box()
            if self.can_load_box(box):
                return True
        return False

    def can_load_at_least_one_group(self, groups: List['BoxItemGroup']) -> bool:
        for group in groups:
            if self.can_load_group(group):
                return True
        return False

    def clone(self) -> 'Container':
        return Container(
            self.id, self.description, self.dx, self.dy, self.dz,
            self.empty_weight, self.load_dx, self.load_dy, self.load_dz,
            self.max_load_weight, Stack()
        )

    def get_load_dx(self) -> int:
        return self.load_dx

    def get_load_dy(self) -> int:
        return self.load_dy

    def get_load_dz(self) -> int:
        return self.load_dz

    def get_stack(self) -> Stack:
        return self.stack

    def get_dx(self) -> int:
        return self.dx

    def get_dy(self) -> int:
        return self.dy

    def get_dz(self) -> int:
        return self.dz

    def fits_inside_group(self, box_item_group: 'BoxItemGroup') -> bool:
        if box_item_group.get_volume() <= self.get_max_load_volume() and box_item_group.get_weight() <= self.get_max_load_weight():
            for i in range(box_item_group.size()):
                box = box_item_group.get(i).get_box()
                for bsv in box.get_stack_values():
                    if bsv.fits_inside_3d(self.load_dx, self.load_dy, self.load_dz):
                        return True
        return False

    def fits_inside_box_item(self, box_item: 'BoxItem') -> bool:
        if box_item.get_volume() <= self.get_max_load_volume() and box_item.get_weight() <= self.get_max_load_weight():
            box = box_item.get_box()
            for bsv in box.get_stack_values():
                if bsv.fits_inside_3d(self.load_dx, self.load_dy, self.load_dz):
                    return True
        return False

    def fits_inside_box(self, box: 'Box') -> bool:
        if box.get_volume() <= self.get_max_load_volume() and box.get_weight() <= self.get_max_load_weight():
            for bsv in box.get_stack_values():
                if bsv.fits_inside_3d(self.load_dx, self.load_dy, self.load_dz):
                    return True
        return False

    def fits_inside_stack(self, stack: Stack) -> bool:
        placements = stack.get_placements()
        for placement in reversed(placements):
            if placement.get_absolute_end_x() >= self.load_dx:
                return False
            if placement.get_absolute_end_y() >= self.load_dy:
                return False
            if placement.get_absolute_end_z() >= self.load_dz:
                return False
        return True

    def __str__(self) -> str:
        if self.dx != self.load_dx or self.dy != self.load_dy or self.dz != self.load_dz:
            return f"Container[{self.id or ''}[{self.dx}x{self.dy}x{self.dz} ({self.load_dx}x{self.load_dy}x{self.load_dz})]]"
        return f"Container[{self.id or ''}[{self.dx}x{self.dy}x{self.dz}]]"

    def __repr__(self) -> str:
        return self.__str__()

