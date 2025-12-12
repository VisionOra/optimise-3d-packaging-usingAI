from __future__ import annotations
from typing import List, Optional

from .box_item import BoxItem


class BoxItemGroup:
    """
    Items which belong together, for example different parts of a single product or order.
    """

    def __init__(self, id_str: str, items: List[BoxItem], index: int = -1):
        self.id = id_str
        self.items = items
        self.index = index
        self.reset_items: Optional[List[BoxItem]] = None

        for item in items:
            item.set_group(self)

    def get_id(self) -> str:
        return self.id

    def get_items(self) -> List[BoxItem]:
        return self.items

    def set_id(self, id_str: str):
        self.id = id_str

    def set_items(self, items: List[BoxItem]):
        self.items = items

    def size(self) -> int:
        return len(self.items)

    def get(self, i: int) -> BoxItem:
        return self.items[i]

    def decrement(self, index: int, count: int = 1) -> bool:
        box_item = self.items[index]
        if not box_item.decrement(count):
            self.items.pop(index)
        return len(self.items) > 0

    def get_box_count(self) -> int:
        return sum(item.get_count() for item in self.items)

    def is_empty(self) -> bool:
        return all(item.is_empty() for item in self.items)

    def remove_empty(self):
        self.items = [item for item in self.items if not item.is_empty()]

    def clone(self) -> 'BoxItemGroup':
        cloned_items = [item.clone() for item in self.items]
        return BoxItemGroup(self.id, cloned_items)

    def get_volume(self) -> int:
        return sum(item.get_volume() for item in self.items)

    def get_weight(self) -> int:
        return sum(item.get_weight() for item in self.items)

    def remove(self, index: int) -> BoxItem:
        return self.items.pop(index)

    def set_index(self, index: int):
        self.index = index

    def get_index(self) -> int:
        return self.index

    def reset(self):
        self.items.clear()
        if self.reset_items:
            self.items.extend(self.reset_items)
            for item in self.reset_items:
                item.reset()

    def mark(self):
        if self.reset_items is None:
            self.reset_items = list(self.items)
        else:
            self.reset_items.clear()
            self.reset_items.extend(self.items)
        for item in self.items:
            item.mark()

    def __str__(self) -> str:
        return f"BoxItemGroup[{self.id}, items={len(self.items)}]"

    def __repr__(self) -> str:
        return self.__str__()

