from __future__ import annotations
from typing import TYPE_CHECKING, List, Optional
from functools import cmp_to_key

if TYPE_CHECKING:
    from ..models.box_stack_value import BoxStackValue

from ..models.point import Point
from ..models.placement import Placement
from .simple_point_3d import SimplePoint3D
from .default_point_3d import DefaultPoint3D


class PointCalculator3D:
    """
    Implementation of extreme points in 3D for bin packing.
    Manages free space points where boxes can be placed.
    """

    def __init__(self, capacity: int = 100):
        self.container_max_x: int = 0
        self.container_max_y: int = 0
        self.container_max_z: int = 0

        self.min_volume_limit: int = 0
        self.min_area_limit: int = 0

        self.values: List[SimplePoint3D] = []
        self.placements: List[Placement] = []

        self.container_placement: Optional[Placement] = None
        self.initial_points: List[SimplePoint3D] = []

    def set_size(self, dx: int, dy: int, dz: int):
        """Set container dimensions."""
        self.container_max_x = dx - 1
        self.container_max_y = dy - 1
        self.container_max_z = dz - 1
        self.container_placement = self._create_container_placement()

    def _create_container_placement(self) -> Placement:
        """Create a virtual placement representing the container."""
        from ..models.box_stack_value import BoxStackValue
        value = BoxStackValue(
            self.container_max_x + 1,
            self.container_max_y + 1,
            self.container_max_z + 1,
            None, -1
        )
        return Placement(
            value,
            DefaultPoint3D(0, 0, 0, self.container_max_x, self.container_max_y, self.container_max_z)
        )

    def clear_to_size(self, dx: int, dy: int, dz: int):
        """Reset and set new container dimensions."""
        self.set_size(dx, dy, dz)
        self.clear()

    def clear(self):
        """Clear all points and reset to initial state."""
        self.values.clear()
        self.placements.clear()

        if not self.initial_points:
            origin = self._create_container_point()
            self.values.append(origin)
        else:
            for point in self.initial_points:
                cloned = point.clone()
                cloned.set_index(len(self.values))
                self.values.append(cloned)

        self.min_area_limit = 0
        self.min_volume_limit = 0

    def _create_container_point(self) -> SimplePoint3D:
        """Create initial point for the container origin."""
        point = DefaultPoint3D(
            0, 0, 0,
            self.container_max_x, self.container_max_y, self.container_max_z,
            self.container_placement,
            self.container_placement,
            self.container_placement
        )
        point.set_index(0)
        return point

    def set_points(self, points: List[Point]):
        """Set initial points for the calculator."""
        self.initial_points = []
        for p in points:
            xy_plane = p.get_min_z() == 0
            yz_plane = p.get_min_x() == 0
            xz_plane = p.get_min_y() == 0

            if p.get_max_x() > self.container_max_x:
                raise ValueError(f"Expected point maxX {p.get_max_x()} <= {self.container_max_x}")
            if p.get_max_y() > self.container_max_y:
                raise ValueError(f"Expected point maxY {p.get_max_y()} <= {self.container_max_y}")
            if p.get_max_z() > self.container_max_z:
                raise ValueError(f"Expected point maxZ {p.get_max_z()} <= {self.container_max_z}")

            new_point = DefaultPoint3D(
                p.get_min_x(), p.get_min_y(), p.get_min_z(),
                p.get_max_x(), p.get_max_y(), p.get_max_z(),
                self.container_placement if xy_plane else None,
                self.container_placement if xz_plane else None,
                self.container_placement if yz_plane else None
            )
            self.initial_points.append(new_point)

        for i, point in enumerate(self.initial_points):
            point.set_index(i)

    def add(self, point: Point, placement: Placement) -> bool:
        """Add a placement at the given point and update available points."""
        index = point.get_index()
        if index == -1:
            # Find the point in our list
            for i, p in enumerate(self.values):
                if p == point:
                    index = i
                    break

        if index == -1 or index >= len(self.values):
            return False

        return self._add_at_index(index, placement)

    def _add_at_index(self, index: int, placement: Placement) -> bool:
        """Add placement at the given index and recalculate points."""
        source = self.values[index]

        xx = placement.get_absolute_end_x() + 1
        yy = placement.get_absolute_end_y() + 1
        zz = placement.get_absolute_end_z() + 1

        new_values: List[SimplePoint3D] = []
        points_to_add: List[SimplePoint3D] = []

        # Generate new points from the placement
        # Point at xx (if within bounds)
        if xx <= self.container_max_x:
            if source.min_y <= placement.get_absolute_end_y() and source.min_z <= placement.get_absolute_end_z():
                new_point = DefaultPoint3D(
                    xx, source.min_y, source.min_z,
                    self.container_max_x, self.container_max_y, self.container_max_z,
                    None, None, placement
                )
                points_to_add.append(new_point)

        # Point at yy (if within bounds)
        if yy <= self.container_max_y:
            if source.min_x <= placement.get_absolute_end_x() and source.min_z <= placement.get_absolute_end_z():
                new_point = DefaultPoint3D(
                    source.min_x, yy, source.min_z,
                    self.container_max_x, self.container_max_y, self.container_max_z,
                    None, placement, None
                )
                points_to_add.append(new_point)

        # Point at zz (if within bounds)
        if zz <= self.container_max_z:
            if source.min_x <= placement.get_absolute_end_x() and source.min_y <= placement.get_absolute_end_y():
                new_point = DefaultPoint3D(
                    source.min_x, source.min_y, zz,
                    self.container_max_x, self.container_max_y, self.container_max_z,
                    placement, None, None
                )
                points_to_add.append(new_point)

        # Filter out overlapping and eclipsed points
        for i, point in enumerate(self.values):
            if i == index:
                continue  # Skip the used point

            # Check if point overlaps with placement
            if self._point_overlaps_placement(point, placement):
                # Point is blocked, try to create constrained versions
                constrained = self._constrain_point(point, placement)
                if constrained:
                    points_to_add.extend(constrained)
            else:
                new_values.append(point)

        # Add new points
        for point in points_to_add:
            if point.get_volume() >= self.min_volume_limit and point.get_area() >= self.min_area_limit:
                if not self._is_eclipsed(point, new_values):
                    new_values.append(point)

        # Sort points by X, Y, Z
        new_values.sort(key=cmp_to_key(SimplePoint3D.comparator_x_then_y_then_z))

        # Update indexes
        for i, point in enumerate(new_values):
            point.set_index(i)

        self.values = new_values
        self.placements.append(placement)

        return len(self.values) > 0

    def _point_overlaps_placement(self, point: SimplePoint3D, placement: Placement) -> bool:
        """Check if a point overlaps with a placement."""
        return not (
            placement.get_absolute_end_x() < point.min_x or
            placement.get_absolute_x() > point.max_x or
            placement.get_absolute_end_y() < point.min_y or
            placement.get_absolute_y() > point.max_y or
            placement.get_absolute_end_z() < point.min_z or
            placement.get_absolute_z() > point.max_z
        )

    def _constrain_point(self, point: SimplePoint3D, placement: Placement) -> List[SimplePoint3D]:
        """Create constrained versions of a point that don't overlap with placement."""
        constrained: List[SimplePoint3D] = []

        # Try constraining in X direction
        if point.min_x < placement.get_absolute_x():
            new_max_x = placement.get_absolute_x() - 1
            if new_max_x >= point.min_x:
                new_point = point.clone_point(new_max_x, point.max_y, point.max_z)
                if new_point.get_volume() >= self.min_volume_limit:
                    constrained.append(new_point)

        # Try constraining in Y direction
        if point.min_y < placement.get_absolute_y():
            new_max_y = placement.get_absolute_y() - 1
            if new_max_y >= point.min_y:
                new_point = point.clone_point(point.max_x, new_max_y, point.max_z)
                if new_point.get_volume() >= self.min_volume_limit:
                    constrained.append(new_point)

        # Try constraining in Z direction
        if point.min_z < placement.get_absolute_z():
            new_max_z = placement.get_absolute_z() - 1
            if new_max_z >= point.min_z:
                new_point = point.clone_point(point.max_x, point.max_y, new_max_z)
                if new_point.get_volume() >= self.min_volume_limit:
                    constrained.append(new_point)

        return constrained

    def _is_eclipsed(self, point: SimplePoint3D, existing: List[SimplePoint3D]) -> bool:
        """Check if a point is completely contained by another point."""
        for other in existing:
            if other.get_volume() >= point.get_volume() and other.get_area() >= point.get_area():
                if other.eclipses(point):
                    return True
        return False

    def get(self, i: int) -> SimplePoint3D:
        """Get point at index."""
        return self.values[i]

    def size(self) -> int:
        """Get number of available points."""
        return len(self.values)

    def is_empty(self) -> bool:
        """Check if there are no available points."""
        return len(self.values) == 0

    def get_max_area(self) -> int:
        """Get the maximum area among all points."""
        if not self.values:
            return 0
        return max(p.get_area() for p in self.values)

    def get_max_volume(self) -> int:
        """Get the maximum volume among all points."""
        if not self.values:
            return 0
        return max(p.get_volume() for p in self.values)

    def set_minimum_area_and_volume_limit(self, area: int, volume: int):
        """Set minimum limits and filter points."""
        if self.min_area_limit != area or self.min_volume_limit != volume:
            self.min_area_limit = area
            self.min_volume_limit = volume
            self._filter_minimums()

    def set_minimum_area_limit(self, min_val: int):
        """Set minimum area limit."""
        if self.min_area_limit != min_val:
            self.min_area_limit = min_val
            self._filter_minimums()

    def set_minimum_volume_limit(self, min_val: int):
        """Set minimum volume limit."""
        if self.min_volume_limit != min_val:
            self.min_volume_limit = min_val
            self._filter_minimums()

    def _filter_minimums(self):
        """Remove points below minimum thresholds."""
        filtered = [
            p for p in self.values
            if p.get_volume() >= self.min_volume_limit and p.get_area() >= self.min_area_limit
        ]
        if len(filtered) != len(self.values):
            self.values = filtered
            for i, p in enumerate(self.values):
                p.set_index(i)

    def get_placements(self) -> List[Placement]:
        """Get all placements."""
        return self.placements

    def calculate_used_volume(self) -> int:
        """Calculate total volume used by placements."""
        return sum(p.get_stack_value().get_box().get_volume() for p in self.placements)

    def calculate_used_weight(self) -> int:
        """Calculate total weight of placements."""
        return sum(p.get_stack_value().get_box().get_weight() for p in self.placements)

    def get_values_as_list(self) -> List[Point]:
        """Get all points as a list."""
        return list(self.values)

    def __iter__(self):
        return iter(self.values)

    def __str__(self) -> str:
        return f"PointCalculator3D[{self.container_max_x + 1}x{self.container_max_y + 1}x{self.container_max_z + 1}, points={len(self.values)}]"

