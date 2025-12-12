from __future__ import annotations
from typing import List, Optional
import time

from .base_packager import Packager, PackagerInterruptedException
from ..models.box_item import BoxItem
from ..models.box_stack_value import BoxStackValue
from ..models.container import Container
from ..models.container_item import ContainerItem
from ..models.placement import Placement
from ..models.stack import Stack
from ..models.packager_result import PackagerResult
from ..points.default_point_3d import DefaultPoint3D


class LargestAreaFitFirstPackager(Packager):
    """
    Largest Area Fit First (LAFF) packager.
    
    The box which covers the largest ground area of the container is placed first;
    its height becomes the level height. Boxes which fill the full remaining height 
    take priority. Subsequent boxes are stacked in the remaining space at the same level,
    the boxes with the greatest volume first.
    """

    def __init__(self):
        super().__init__()

    @staticmethod
    def new_builder() -> 'LargestAreaFitFirstPackagerBuilder':
        return LargestAreaFitFirstPackagerBuilder()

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
        """Pack items into containers using LAFF algorithm."""
        if not box_items or not container_items:
            return []

        remaining_items = self._clone_box_items(box_items)
        results: List[Container] = []

        while remaining_items and len(results) < max_containers:
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            best_result = None
            best_container_idx = -1

            for i, container_item in enumerate(container_items):
                if not container_item.is_available():
                    continue

                container = container_item.get_container()
                result = self._pack_into_container(container, remaining_items, deadline)
                
                if result is not None and result.size() > 0:
                    if best_result is None or result.size() > best_result.size():
                        best_result = result
                        best_container_idx = i

                    if result.size() == len(remaining_items):
                        break

            if best_result is None or best_result.size() == 0:
                break

            container_items[best_container_idx].decrement()
            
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
            return None

        return results

    def _pack_into_container(
        self,
        container: Container,
        box_items: List[BoxItem],
        deadline: Optional[int]
    ) -> Optional[Stack]:
        """Pack items into a single container using LAFF."""
        stack = Stack()
        
        fitting_items = [
            item.clone() for item in box_items
            if container.fits_inside_box(item.get_box())
        ]

        if not fitting_items:
            return stack

        remaining_weight = container.get_max_load_weight()
        remaining_volume = container.get_max_load_volume()

        level_offset = 0

        while remaining_weight > 0 and remaining_volume > 0 and fitting_items:
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            # Get first box for new level (largest area)
            first_result = self._get_first_placement_for_level(
                fitting_items, container, level_offset, remaining_weight
            )
            
            if first_result is None:
                break

            first_placement, first_item_idx = first_result
            level_height = first_placement.get_stack_value().get_dz()
            
            # Add first placement
            stack.add(first_placement)
            remaining_weight -= first_placement.get_weight()
            remaining_volume -= first_placement.get_volume()
            
            # Update items
            fitting_items[first_item_idx].decrement()
            if fitting_items[first_item_idx].is_empty():
                fitting_items.pop(first_item_idx)

            # Now fill the rest of the level using a simple 2D packing approach
            # Track occupied regions on this level
            occupied_regions = [(
                0, 0,  # x, y start
                first_placement.get_stack_value().get_dx(),
                first_placement.get_stack_value().get_dy()
            )]
            
            # Try to fit more boxes on this level
            level_changed = True
            while level_changed and fitting_items:
                level_changed = False
                
                if self._check_deadline(deadline):
                    raise PackagerInterruptedException()
                
                # Filter items by remaining capacity and level height
                level_fitting_items = [
                    (idx, item) for idx, item in enumerate(fitting_items)
                    if (item.get_box().get_volume() <= remaining_volume and
                        item.get_box().get_weight() <= remaining_weight)
                ]
                
                if not level_fitting_items:
                    break
                
                # Sort by volume (largest first)
                level_fitting_items.sort(key=lambda x: x[1].get_box().get_volume(), reverse=True)
                
                for original_idx, box_item in level_fitting_items:
                    box = box_item.get_box()
                    placement_found = False
                    
                    for stack_value in box.get_stack_values():
                        # Check if this rotation fits in the level height
                        if stack_value.get_dz() > level_height:
                            continue
                        
                        # Try to find a position that doesn't overlap
                        position = self._find_position_on_level(
                            stack_value, occupied_regions, container, level_offset
                        )
                        
                        if position is not None:
                            x, y = position
                            point = DefaultPoint3D(
                                x, y, level_offset,
                                container.get_load_dx() - 1,
                                container.get_load_dy() - 1,
                                level_offset + level_height - 1
                            )
                            placement = Placement(stack_value, point)
                            
                            stack.add(placement)
                            remaining_weight -= placement.get_weight()
                            remaining_volume -= placement.get_volume()
                            
                            # Add to occupied regions
                            occupied_regions.append((
                                x, y,
                                stack_value.get_dx(),
                                stack_value.get_dy()
                            ))
                            
                            # Update items
                            fitting_items[original_idx].decrement()
                            if fitting_items[original_idx].is_empty():
                                fitting_items.pop(original_idx)
                            
                            level_changed = True
                            placement_found = True
                            break
                    
                    if placement_found:
                        break
            
            # Move to next level
            level_offset += level_height
            
            # Filter items that can still fit in remaining height
            remaining_height = container.get_load_dz() - level_offset
            if remaining_height <= 0:
                break
                
            fitting_items = [
                item for item in fitting_items
                if (item.get_box().get_volume() <= remaining_volume and
                    item.get_box().get_weight() <= remaining_weight and
                    item.get_box().fits_inside(container.get_load_dx(), container.get_load_dy(), remaining_height))
            ]

        return stack
    
    def _find_position_on_level(
        self,
        stack_value: BoxStackValue,
        occupied_regions: List[tuple],
        container: Container,
        level_offset: int
    ) -> Optional[tuple]:
        """Find a valid position for a box on the current level."""
        box_dx = stack_value.get_dx()
        box_dy = stack_value.get_dy()
        
        # Try positions in a grid pattern
        # Start from origin and move right, then down
        for y in range(0, container.get_load_dy() - box_dy + 1):
            for x in range(0, container.get_load_dx() - box_dx + 1):
                if not self._overlaps_any(x, y, box_dx, box_dy, occupied_regions):
                    return (x, y)
        
        return None
    
    def _overlaps_any(
        self,
        x: int, y: int,
        dx: int, dy: int,
        occupied_regions: List[tuple]
    ) -> bool:
        """Check if a box at (x,y) with size (dx,dy) overlaps any occupied region."""
        for ox, oy, odx, ody in occupied_regions:
            # Check for overlap
            if not (x + dx <= ox or x >= ox + odx or y + dy <= oy or y >= oy + ody):
                return True
        return False
    
    def _get_first_placement_for_level(
        self,
        items: List[BoxItem],
        container: Container,
        level_offset: int,
        remaining_weight: int
    ) -> Optional[tuple]:
        """Get first placement for a new level (largest area first)."""
        best_placement = None
        best_item_idx = -1
        best_area = -1
        
        remaining_height = container.get_load_dz() - level_offset

        for item_idx, box_item in enumerate(items):
            box = box_item.get_box()
            
            if box.get_weight() > remaining_weight:
                continue

            for stack_value in box.get_stack_values():
                if not stack_value.fits_inside_3d(
                    container.get_load_dx(),
                    container.get_load_dy(),
                    remaining_height
                ):
                    continue

                area = stack_value.get_area()
                if area > best_area:
                    # Place at origin of level
                    point = DefaultPoint3D(
                        0, 0, level_offset,
                        container.get_load_dx() - 1,
                        container.get_load_dy() - 1,
                        container.get_load_dz() - 1
                    )
                    best_placement = Placement(stack_value, point)
                    best_item_idx = item_idx
                    best_area = area

        if best_placement is None:
            return None

        return best_placement, best_item_idx

class LargestAreaFitFirstPackagerBuilder:
    def __init__(self):
        pass

    def build(self) -> LargestAreaFitFirstPackager:
        return LargestAreaFitFirstPackager()

