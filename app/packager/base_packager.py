from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional
import time

from ..models.box_item import BoxItem
from ..models.box_item_group import BoxItemGroup
from ..models.container import Container
from ..models.container_item import ContainerItem
from ..models.stack import Stack
from ..models.packager_result import PackagerResult


class PackagerInterruptedException(Exception):
    """Exception raised when packaging is interrupted (timeout)."""
    pass


class Packager(ABC):
    """
    Abstract base class for bin packers.
    Fit boxes into container, i.e. perform bin packing to a single container.
    Thread-safe implementation.
    """

    def __init__(self):
        pass

    @abstractmethod
    def pack(
        self,
        container_items: List[ContainerItem],
        box_items: List[BoxItem],
        max_containers: int = 1,
        deadline: Optional[int] = None
    ) -> PackagerResult:
        """
        Pack boxes into containers.
        
        Args:
            container_items: Available containers
            box_items: Boxes to pack
            max_containers: Maximum number of containers to use
            deadline: Optional deadline timestamp in milliseconds
            
        Returns:
            PackagerResult with packed containers
        """
        pass

    def _check_deadline(self, deadline: Optional[int]) -> bool:
        """Check if deadline has passed."""
        if deadline is None:
            return False
        return time.time() * 1000 > deadline

    def _filter_fitting_boxes(self, box_items: List[BoxItem], container: Container) -> List[BoxItem]:
        """Filter boxes that can fit in the container."""
        return [
            item for item in box_items
            if container.fits_inside_box(item.get_box())
        ]

    def _clone_box_items(self, box_items: List[BoxItem]) -> List[BoxItem]:
        """Clone box items for safe manipulation."""
        return [item.clone() for item in box_items]

    def close(self):
        """Clean up resources."""
        pass

