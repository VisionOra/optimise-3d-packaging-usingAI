from __future__ import annotations
from typing import List, Optional
import time
from functools import cmp_to_key

from .base_packager import Packager, PackagerInterruptedException
from ..models.box import Box
from ..models.box_item import BoxItem
from ..models.box_stack_value import BoxStackValue
from ..models.container import Container
from ..models.container_item import ContainerItem
from ..models.placement import Placement
from ..models.stack import Stack
from ..models.packager_result import PackagerResult
from ..models.point import Point
from ..points.point_calculator_3d import PointCalculator3D


class PlainPackager(Packager):
    """
    Simple packager that selects the box with the highest volume first,
    then places it into the point with the lowest z coordinate (best supported).
    """

    def __init__(self):
        super().__init__()

    @staticmethod
    def new_builder() -> 'PlainPackagerBuilder':
        return PlainPackagerBuilder()

    def pack(
        self,
        container_items: List[ContainerItem],
        box_items: List[BoxItem],
        max_containers: int = 1,
        deadline: Optional[int] = None
    ) -> PackagerResult:
        start_time = int(time.time() * 1000)

        try:
            containers = self._pack_items(container_items, box_items, max_containers, deadline)
            duration = int(time.time() * 1000) - start_time
            
            if containers is None:
                return PackagerResult([], duration, True)
            
            return PackagerResult(containers, duration, False)
        except PackagerInterruptedException:
            duration = int(time.time() * 1000) - start_time
            return PackagerResult([], duration, True)

    def _pack_items(
        self,
        container_items: List[ContainerItem],
        box_items: List[BoxItem],
        max_containers: int,
        deadline: Optional[int]
    ) -> Optional[List[Container]]:
        """Pack items into containers."""
        if not box_items or not container_items:
            return []

        # Clone box items to avoid modifying originals
        remaining_items = self._clone_box_items(box_items)
        results: List[Container] = []

        while remaining_items and len(results) < max_containers:
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            # Find best container for remaining items
            best_result = None
            best_container_idx = -1

            for i, container_item in enumerate(container_items):
                if not container_item.is_available():
                    continue

                container = container_item.get_container()
                
                # Try to pack into this container
                result = self._pack_into_container(container, remaining_items, deadline)
                
                if result is not None and result.size() > 0:
                    if best_result is None or result.size() > best_result.size():
                        best_result = result
                        best_container_idx = i

                    # If we packed everything, stop
                    if result.size() == len(remaining_items):
                        break

            if best_result is None or best_result.size() == 0:
                # Cannot pack any more
                break

            # Accept best result
            container_items[best_container_idx].decrement()
            
            # Create container with placements
            container = container_items[best_container_idx].get_container().clone()
            container.stack.add_all(best_result.get_placements())
            results.append(container)

            # Remove packed items
            packed_indices = set()
            for placement in best_result.get_placements():
                box_item = placement.get_box_item()
                if box_item:
                    packed_indices.add(box_item.get_index())

            new_remaining = []
            for item in remaining_items:
                if item.get_index() not in packed_indices:
                    new_remaining.append(item)
                elif item.get_count() > 1:
                    item.decrement()
                    new_remaining.append(item)

            remaining_items = new_remaining

        if remaining_items:
            return None  # Could not pack all items

        return results

    def _pack_into_container(
        self,
        container: Container,
        box_items: List[BoxItem],
        deadline: Optional[int]
    ) -> Optional[Stack]:
        """Pack items into a single container."""
        stack = Stack()
        
        # Filter items that fit
        fitting_items = [
            item for item in box_items
            if container.fits_inside_box(item.get_box())
        ]

        if not fitting_items:
            return stack

        # Sort by volume (largest first)
        fitting_items.sort(key=lambda x: x.get_box().get_volume(), reverse=True)

        # Initialize point calculator
        point_calc = PointCalculator3D()
        point_calc.clear_to_size(container.get_load_dx(), container.get_load_dy(), container.get_load_dz())

        remaining_weight = container.get_max_load_weight()
        remaining_volume = container.get_max_load_volume()

        items_to_pack = self._clone_box_items(fitting_items)

        while items_to_pack and not point_calc.is_empty():
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            # Find best placement
            best_placement = None
            best_item_idx = -1
            best_point_idx = -1

            for item_idx, box_item in enumerate(items_to_pack):
                box = box_item.get_box()
                
                if box.get_weight() > remaining_weight:
                    continue
                if box.get_volume() > remaining_volume:
                    continue

                # Try each rotation
                for stack_value in box.get_stack_values():
                    # Try each point (prefer lower z)
                    for point_idx in range(point_calc.size()):
                        point = point_calc.get(point_idx)
                        
                        if not point.fits_3d(stack_value):
                            continue

                        # Found a valid placement
                        placement = Placement(stack_value, point)

                        if best_placement is None:
                            best_placement = placement
                            best_item_idx = item_idx
                            best_point_idx = point_idx
                        else:
                            # Prefer lower z, then lower y, then lower x
                            if self._is_better_placement(placement, best_placement):
                                best_placement = placement
                                best_item_idx = item_idx
                                best_point_idx = point_idx

            if best_placement is None:
                break

            # Accept placement
            stack.add(best_placement)
            point_calc.add(point_calc.get(best_point_idx), best_placement)

            remaining_weight -= best_placement.get_weight()
            remaining_volume -= best_placement.get_volume()

            # Update items
            items_to_pack[best_item_idx].decrement()
            if items_to_pack[best_item_idx].is_empty():
                items_to_pack.pop(best_item_idx)

            # Filter items that no longer fit
            items_to_pack = [
                item for item in items_to_pack
                if item.get_box().get_weight() <= remaining_weight and
                   item.get_box().get_volume() <= remaining_volume
            ]

        return stack

    def _is_better_placement(self, new_placement: Placement, current_best: Placement) -> bool:
        """Check if new placement is better than current best."""
        # Prefer lower z (more support)
        if new_placement.get_absolute_z() < current_best.get_absolute_z():
            return True
        if new_placement.get_absolute_z() > current_best.get_absolute_z():
            return False

        # Then prefer lower y
        if new_placement.get_absolute_y() < current_best.get_absolute_y():
            return True
        if new_placement.get_absolute_y() > current_best.get_absolute_y():
            return False

        # Then prefer lower x
        return new_placement.get_absolute_x() < current_best.get_absolute_x()


class PlainPackagerBuilder:
    def __init__(self):
        pass

    def build(self) -> PlainPackager:
        return PlainPackager()

