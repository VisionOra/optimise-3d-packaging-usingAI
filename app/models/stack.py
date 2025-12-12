from __future__ import annotations
from typing import List, Iterator

from .placement import Placement


class Stack:
    """Collection of placements in a container."""

    def __init__(self):
        self.entries: List[Placement] = []

    def add_all(self, placements: List[Placement]):
        for p in placements:
            self.add(p)

    def get_placements(self) -> List[Placement]:
        return self.entries

    def add(self, e: Placement):
        self.entries.append(e)

    def remove(self, e: Placement):
        self.entries.remove(e)

    def clear(self):
        self.entries.clear()

    def get_weight(self) -> int:
        return sum(entry.get_stack_value().get_box().get_weight() for entry in self.entries)

    def get_dz(self) -> int:
        if not self.entries:
            return 0
        return max(entry.get_absolute_end_z() for entry in self.entries)

    def get_volume(self) -> int:
        return sum(entry.get_stack_value().get_box().get_volume() for entry in self.entries)

    def is_empty(self) -> bool:
        return len(self.entries) == 0

    def size(self) -> int:
        return len(self.entries)

    def set_size(self, size: int):
        while size < len(self.entries):
            self.entries.pop()

    def __iter__(self) -> Iterator[Placement]:
        return iter(self.entries)

    def __len__(self) -> int:
        return len(self.entries)

    def __str__(self) -> str:
        return f"Stack[{len(self.entries)} placements]"

    def __repr__(self) -> str:
        return self.__str__()

