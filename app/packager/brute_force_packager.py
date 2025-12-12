from __future__ import annotations
from typing import List, Optional, Tuple
import time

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
from ..iterator.permutation_rotation_iterator import PermutationRotationIterator, PermutationRotationState


class BruteForcePackager(Packager):
    """
    Brute force packager that tries all permutations, rotations, and points.
    
    Note: This algorithm uses a recursive approach. It is not intended for more 
    than ~10 boxes due to exponential complexity.
    """

    def __init__(self):
        super().__init__()

    @staticmethod
    def new_builder() -> 'BruteForcePackagerBuilder':
        return BruteForcePackagerBuilder()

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
        except RecursionError:
            # Stack overflow - too many boxes
            duration = int(time.time() * 1000) - start_time
            return PackagerResult([], duration, True)

    def _pack_items(
        self,
        container_items: List[ContainerItem],
        box_items: List[BoxItem],
        max_containers: int,
        deadline: Optional[int]
    ) -> Optional[List[Container]]:
        """Pack items using brute force."""
        if not box_items or not container_items:
            return []

        remaining_items = self._clone_box_items(box_items)
        results: List[Container] = []

        while remaining_items and len(results) < max_containers:
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            best_result = None
            best_container_idx = -1
            best_state: Optional[PermutationRotationState] = None

            for i, container_item in enumerate(container_items):
                if not container_item.is_available():
                    continue

                container = container_item.get_container()
                result = self._pack_into_container(container, remaining_items, deadline)
                
                if result is not None:
                    stack, state = result
                    if stack.size() > 0:
                        if best_result is None or stack.size() > best_result.size():
                            best_result = stack
                            best_container_idx = i
                            best_state = state

                        if stack.size() == len(remaining_items):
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
    ) -> Optional[Tuple[Stack, PermutationRotationState]]:
        """Pack items into a single container using brute force."""
        fitting_items = [
            item.clone() for item in box_items
            if container.fits_inside_box(item.get_box())
        ]

        if not fitting_items:
            return Stack(), None

        # Create iterator for all permutations and rotations
        iterator = PermutationRotationIterator(
            fitting_items,
            container.get_load_dx(),
            container.get_load_dy(),
            container.get_load_dz(),
            container.get_max_load_weight()
        )

        if iterator.length() == 0:
            return Stack(), None

        best_stack = Stack()
        best_state: Optional[PermutationRotationState] = None

        # Iterate over all permutations
        while True:
            if self._check_deadline(deadline):
                raise PackagerInterruptedException()

            # Try all rotations for current permutation
            best_rotation_count = 0
            
            while True:
                point_calc = PointCalculator3D()
                point_calc.clear_to_size(
                    container.get_load_dx(),
                    container.get_load_dy(),
                    container.get_load_dz()
                )

                placements: List[Placement] = []
                count = self._pack_permutation(
                    iterator, point_calc, container.get_max_load_weight(),
                    0, placements, deadline
                )

                if count > best_rotation_count:
                    best_rotation_count = count

                if count > best_stack.size():
                    best_stack = Stack()
                    for p in placements[:count]:
                        best_stack.add(p)
                    best_state = iterator.get_state()

                    if count == iterator.length():
                        # Best possible result
                        return best_stack, best_state

                # Next rotation
                rotation_idx = iterator.next_rotation(count)
                if rotation_idx == -1:
                    break

            # Next permutation
            perm_idx = iterator.next_permutation(best_rotation_count)
            if perm_idx == -1:
                break

        return best_stack, best_state

    def _pack_permutation(
        self,
        iterator: PermutationRotationIterator,
        point_calc: PointCalculator3D,
        max_weight: int,
        placement_idx: int,
        placements: List[Placement],
        deadline: Optional[int]
    ) -> int:
        """Recursively pack boxes using current permutation/rotation."""
        if self._check_deadline(deadline):
            raise PackagerInterruptedException()

        if placement_idx >= iterator.length():
            return placement_idx

        stack_value = iterator.get_stack_value(placement_idx)
        box_weight = stack_value.get_box().get_weight()

        if box_weight > max_weight:
            return placement_idx

        # Try each point
        best_count = placement_idx

        for point_idx in range(point_calc.size()):
            point = point_calc.get(point_idx)

            if not point.fits_3d(stack_value):
                continue

            # Create placement
            placement = Placement(stack_value, point)
            
            # Clone point calculator state for recursion
            saved_values = [p.clone() for p in point_calc.values]
            saved_placements = list(point_calc.placements)

            point_calc.add(point, placement)

            if len(placements) <= placement_idx:
                placements.append(placement)
            else:
                placements[placement_idx] = placement

            # Recurse
            count = self._pack_permutation(
                iterator, point_calc, max_weight - box_weight,
                placement_idx + 1, placements, deadline
            )

            if count > best_count:
                best_count = count

            if best_count >= iterator.length():
                # Found best possible
                return best_count

            # Restore state
            point_calc.values = saved_values
            point_calc.placements = saved_placements
            for i, p in enumerate(point_calc.values):
                p.set_index(i)

        return best_count


class BruteForcePackagerBuilder:
    def __init__(self):
        pass

    def build(self) -> BruteForcePackager:
        return BruteForcePackager()

