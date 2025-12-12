from __future__ import annotations
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .box import Box
    from .box_item_group import BoxItemGroup


class BoxItem:
    """
    A Box repeated one or more times. Typically corresponding to an
    order-line, but can also represent multiple products which share the same size.
    """

    def __init__(self, box: 'Box', count: int = 1, index: int = -1):
        self.box = box
        self.count = count
        self.index = index
        self.reset_count = count
        self.group: Optional['BoxItemGroup'] = None

        box.set_box_item(self)

    def get_count(self) -> int:
        return self.count

    def get_box(self) -> 'Box':
        return self.box

    def decrement(self, value: int = 1) -> bool:
        self.count -= value
        return self.count > 0

    def is_empty(self) -> bool:
        return self.count == 0

    def clone(self) -> 'BoxItem':
        return BoxItem(self.box, self.count, self.index)

    def set_index(self, index: int):
        self.index = index

    def get_index(self) -> int:
        return self.index

    def get_volume(self) -> int:
        return self.count * self.box.get_volume()

    def get_weight(self) -> int:
        return self.count * self.box.get_weight()

    def set_count(self, count: int):
        self.count = count

    def reset(self):
        self.count = self.reset_count

    def set_reset_count(self, reset_count: int):
        self.reset_count = reset_count

    def decrement_reset_count(self):
        self.reset_count -= 1

    def mark(self):
        self.reset_count = self.count

    def set_group(self, group: 'BoxItemGroup'):
        self.group = group

    def get_group(self) -> Optional['BoxItemGroup']:
        return self.group

    def __str__(self) -> str:
        return f"{self.count}x{self.box} #{self.index}"

    def __repr__(self) -> str:
        return self.__str__()

