from __future__ import annotations
from typing import List, Optional

from .container import Container


class ContainerItemBuilder:
    def __init__(self):
        self.items: List[ContainerItem] = []

    def with_containers(self, containers: List[Container]) -> 'ContainerItemBuilder':
        for container in containers:
            self.items.append(ContainerItem(container, 2147483647))  # Integer.MAX_VALUE
        return self

    def with_container(self, container: Container, limit: int = 2147483647) -> 'ContainerItemBuilder':
        self.items.append(ContainerItem(container, limit))
        return self

    def build(self) -> List['ContainerItem']:
        return self.items


class ContainerItem:
    """A Container repeated one or more times."""

    @staticmethod
    def new_list_builder() -> ContainerItemBuilder:
        return ContainerItemBuilder()

    @staticmethod
    def max_load_volume_comparator(o1: 'ContainerItem', o2: 'ContainerItem') -> int:
        v1 = o1.get_container().get_max_load_volume()
        v2 = o2.get_container().get_max_load_volume()
        return (v1 > v2) - (v1 < v2)

    @staticmethod
    def max_load_weight_comparator(o1: 'ContainerItem', o2: 'ContainerItem') -> int:
        w1 = o1.get_container().get_max_load_weight()
        w2 = o2.get_container().get_max_load_weight()
        return (w1 > w2) - (w1 < w2)

    def __init__(self, container: Container, count: int):
        self.container = container
        self.count = count
        self.index = -1

    def set_index(self, index: int):
        self.index = index

    def get_index(self) -> int:
        return self.index

    def get_count(self) -> int:
        return self.count

    def set_count(self, count: int):
        self.count = count

    def get_container(self) -> Container:
        return self.container

    def is_available(self) -> bool:
        return self.count > 0

    def decrement(self, value: int = 1) -> bool:
        self.count -= value
        return self.count > 0

    def __str__(self) -> str:
        return f"ContainerItem[{self.container}, count={self.count}]"

    def __repr__(self) -> str:
        return self.__str__()

