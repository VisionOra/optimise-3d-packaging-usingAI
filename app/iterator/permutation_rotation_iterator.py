from __future__ import annotations
from typing import List, Optional
from dataclasses import dataclass

from ..models.box import Box
from ..models.box_item import BoxItem
from ..models.box_stack_value import BoxStackValue


@dataclass
class PermutationRotationState:
    """Stores the state of permutations and rotations."""
    rotations: List[int]
    permutations: List[int]


class PermutationRotationIterator:
    """
    Iterator for box permutations and rotations.
    Used by brute-force packager to try all combinations.
    """

    def __init__(self, box_items: List[BoxItem], dx: int, dy: int, dz: int, max_load_weight: int):
        self.dx = dx
        self.dy = dy
        self.dz = dz
        self.max_load_weight = max_load_weight
        self.volume = dx * dy * dz

        # Filter and prepare stackable items
        self.stackable_items: List[Optional[BoxItem]] = [None] * len(box_items)
        self.excluded: List[BoxItem] = []

        for i, box_item in enumerate(box_items):
            box = box_item.get_box()
            
            if box.get_weight() > max_load_weight:
                self.excluded.append(box_item)
                continue
            
            if box.get_volume() > self.volume:
                self.excluded.append(box_item)
                continue

            bound_rotations = box.rotations(dx, dy, dz)
            if not bound_rotations:
                self.excluded.append(box_item)
                continue

            # Clone box with filtered rotations
            cloned_rotations = [v.clone() for v in bound_rotations]
            cloned_box = Box(
                box.id, box.description, box.volume, box.weight,
                cloned_rotations, dict(box.properties), None
            )
            self.stackable_items[i] = BoxItem(cloned_box, box_item.get_count(), i)

        # Initialize permutation arrays
        count = sum(item.get_count() for item in self.stackable_items if item is not None)
        
        self.min_box_volume: List[int] = [0] * count
        self.rotations: List[int] = [0] * count
        self.reset: List[int] = [0] * count
        self.permutations: List[int] = []

        self._initiate_permutation(count)

    def _initiate_permutation(self, remaining_count: int):
        """Initialize permutation array."""
        self.rotations = [0] * remaining_count
        self.reset = [0] * remaining_count
        
        permutations = []
        for j, value in enumerate(self.stackable_items):
            if value is not None and not value.is_empty():
                for _ in range(value.get_count()):
                    permutations.append(j)

        self.permutations = permutations
        
        if permutations:
            self._calculate_min_stackable_volume(0)

    def _calculate_min_stackable_volume(self, offset: int):
        """Calculate minimum stackable volume from offset."""
        if offset >= len(self.permutations):
            return

        min_volume = float('inf')
        for i in range(offset, len(self.permutations)):
            item = self.stackable_items[self.permutations[i]]
            if item is not None:
                vol = item.get_box().get_volume()
                if vol < min_volume:
                    min_volume = vol

        for i in range(offset, len(self.permutations)):
            self.min_box_volume[i] = min_volume if min_volume != float('inf') else 0

    def get_stack_value(self, index: int) -> BoxStackValue:
        """Get stack value for given permutation index."""
        box_item = self.stackable_items[self.permutations[index]]
        return box_item.get_box().get_stack_value(self.rotations[index])

    def get_min_box_volume(self, offset: int) -> int:
        """Get minimum box volume from offset."""
        if offset >= len(self.min_box_volume):
            return 0
        return self.min_box_volume[offset]

    def get_min_stackable_area_index(self, offset: int) -> int:
        """Get index of box with minimum stackable area."""
        if offset >= len(self.permutations):
            return offset

        min_area = float('inf')
        min_index = offset

        for i in range(offset, len(self.permutations)):
            stack_value = self.get_stack_value(i)
            if stack_value.get_area() < min_area:
                min_area = stack_value.get_area()
                min_index = i

        return min_index

    def length(self) -> int:
        """Get number of items to place."""
        return len(self.permutations)

    def next_rotation(self, max_index: int = -1) -> int:
        """Move to next rotation, returns index that changed or -1."""
        if max_index == -1:
            max_index = len(self.rotations) - 1

        for i in range(max_index, -1, -1):
            box_item = self.stackable_items[self.permutations[i]]
            num_rotations = len(box_item.get_box().get_stack_values())
            
            if self.rotations[i] < num_rotations - 1:
                self.rotations[i] += 1
                # Reset rotations after this index
                for j in range(i + 1, len(self.rotations)):
                    self.rotations[j] = self.reset[j]
                return i

        return -1

    def reset_rotations(self):
        """Reset all rotations to initial state."""
        self.rotations = list(self.reset)

    def next_permutation(self, max_index: int = -1) -> int:
        """Move to next permutation, returns index that changed or -1."""
        self.reset_rotations()

        if max_index == -1:
            max_index = len(self.permutations) - 1

        while max_index >= 0:
            permutations = self.permutations
            current = permutations[max_index]

            # Find next larger element to the right
            min_index = -1
            for i in range(max_index + 1, len(permutations)):
                if permutations[i] > current:
                    if min_index == -1 or permutations[i] < permutations[min_index]:
                        min_index = i

            if min_index == -1:
                max_index -= 1
                continue

            # Swap
            permutations[max_index] = permutations[min_index]
            permutations[min_index] = current

            # Sort suffix
            suffix = sorted(permutations[max_index + 1:])
            permutations[max_index + 1:] = suffix

            self._calculate_min_stackable_volume(max_index)
            return max_index

        return -1

    def get_state(self) -> PermutationRotationState:
        """Get current state."""
        return PermutationRotationState(
            rotations=list(self.rotations),
            permutations=list(self.permutations)
        )

    def get_permutation(self, index: int) -> BoxItem:
        """Get box item at permutation index."""
        return self.stackable_items[self.permutations[index]]

    def get_excluded(self) -> List[BoxItem]:
        """Get excluded items."""
        return self.excluded

    def remove_permutations(self, count: int):
        """Remove first n items from permutations."""
        for i in range(count):
            item = self.stackable_items[self.permutations[i]]
            item.decrement()
            if item.is_empty():
                self.stackable_items[self.permutations[i]] = None

        self._initiate_permutation(len(self.rotations) - count)

