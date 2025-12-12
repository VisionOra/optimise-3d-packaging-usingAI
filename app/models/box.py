from __future__ import annotations
from typing import TYPE_CHECKING, List, Optional, Dict, Any
import copy

if TYPE_CHECKING:
    from .container import Container
    from .box_item import BoxItem

from .rotation import Rotation, TWO_D
from .box_stack_value import BoxStackValue
from .surface import Surface


class BoxBuilder:
    def __init__(self):
        self.weight: Optional[int] = None
        self.id: Optional[str] = None
        self.description: Optional[str] = None
        self.properties: Optional[Dict[str, Any]] = None
        self.box_item: Optional['BoxItem'] = None
        self.dx: int = -1
        self.dy: int = -1
        self.dz: int = -1
        self.rotation: Optional[Rotation] = None

    def with_size(self, dx: int, dy: int, dz: int) -> 'BoxBuilder':
        self.dx = dx
        self.dy = dy
        self.dz = dz
        return self

    def with_rotate_2d(self) -> 'BoxBuilder':
        return self.with_rotation(TWO_D)

    def with_rotate_3d(self) -> 'BoxBuilder':
        from .rotation import THREE_D
        return self.with_rotation(THREE_D)

    def with_rotation(self, rotation: Rotation) -> 'BoxBuilder':
        self.rotation = rotation
        return self

    def with_box_item(self, box_item: 'BoxItem') -> 'BoxBuilder':
        self.box_item = box_item
        return self

    def with_description(self, description: str) -> 'BoxBuilder':
        self.description = description
        return self

    def with_property(self, id_key: str, obj: Any) -> 'BoxBuilder':
        if self.properties is None:
            self.properties = {}
        self.properties[id_key] = obj
        return self

    def with_properties(self, properties: Dict[str, Any]) -> 'BoxBuilder':
        if self.properties is None:
            self.properties = {}
        self.properties.update(properties)
        return self

    def with_id(self, id_str: str) -> 'BoxBuilder':
        self.id = id_str
        return self

    def with_weight(self, weight: int) -> 'BoxBuilder':
        self.weight = weight
        return self

    def _get_stack_values(self) -> List[BoxStackValue]:
        stack_values: List[BoxStackValue] = []
        rotation = self.rotation

        dx, dy, dz = self.dx, self.dy, self.dz

        if dx == dy and dx == dz:  # cube - all sides equal
            if rotation.is_0() or rotation.is_90():
                stack_values.append(BoxStackValue(dx, dy, dz, rotation.get_sides(), len(stack_values)))
        elif dx == dy:  # two square sides (top/bottom)
            if rotation.is_xy():
                stack_values.append(BoxStackValue(dx, dx, dz, rotation.get_xy_surfaces(), len(stack_values)))
            if rotation.is_xz() or rotation.is_yz():
                zero = rotation.is_xz0() or rotation.is_yz0()
                ninety = rotation.is_xz90() or rotation.is_yz90()
                if zero:
                    stack_values.append(BoxStackValue(dx, dz, dx, rotation.get_yz_and_xz_surfaces_0(), len(stack_values)))
                if ninety:
                    stack_values.append(BoxStackValue(dz, dx, dx, rotation.get_yz_and_xz_surfaces_90(), len(stack_values)))
        elif dz == dy:  # two square sides (front/back)
            if rotation.is_yz():
                stack_values.append(BoxStackValue(dy, dy, dx, rotation.get_yz_surfaces(), len(stack_values)))
            if rotation.is_xy() or rotation.is_xz():
                zero = rotation.is_xy0() or rotation.is_xz0()
                ninety = rotation.is_xy90() or rotation.is_xz90()
                if zero:
                    stack_values.append(BoxStackValue(dx, dz, dz, rotation.get_xy_and_xz_surfaces_0(), len(stack_values)))
                if ninety:
                    stack_values.append(BoxStackValue(dz, dx, dz, rotation.get_xy_and_xz_surfaces_90(), len(stack_values)))
        elif dx == dz:  # two square sides (left/right)
            if rotation.is_xz():
                stack_values.append(BoxStackValue(dx, dx, dy, rotation.get_xz_surfaces(), len(stack_values)))
            if rotation.is_xy() or rotation.is_yz():
                zero = rotation.is_xy0() or rotation.is_yz0()
                ninety = rotation.is_xy90() or rotation.is_yz90()
                if zero:
                    stack_values.append(BoxStackValue(dx, dy, dx, rotation.get_xy_and_yz_surfaces_0(), len(stack_values)))
                if ninety:
                    stack_values.append(BoxStackValue(dy, dx, dx, rotation.get_xy_and_yz_surfaces_90(), len(stack_values)))
        else:  # no equal length edges
            if rotation.is_xy0():
                stack_values.append(BoxStackValue(dx, dy, dz, rotation.get_xy0_surfaces(), len(stack_values)))
            if rotation.is_xy90():
                stack_values.append(BoxStackValue(dy, dx, dz, rotation.get_xy90_surfaces(), len(stack_values)))
            if rotation.is_xz0():
                stack_values.append(BoxStackValue(dx, dz, dy, rotation.get_xz0_surfaces(), len(stack_values)))
            if rotation.is_xz90():
                stack_values.append(BoxStackValue(dz, dx, dy, rotation.get_xz90_surfaces(), len(stack_values)))
            if rotation.is_yz0():
                stack_values.append(BoxStackValue(dz, dy, dx, rotation.get_yz0_surfaces(), len(stack_values)))
            if rotation.is_yz90():
                stack_values.append(BoxStackValue(dy, dz, dx, rotation.get_yz90_surfaces(), len(stack_values)))

        if not stack_values:
            raise ValueError("Expected at least one stackable surface")

        return stack_values

    def build(self) -> 'Box':
        if self.dx == -1 or self.dy == -1 or self.dz == -1:
            raise ValueError("No size")
        if self.weight is None:
            raise ValueError("No weight")

        if self.rotation is None:
            self.rotation = TWO_D

        if self.properties is None:
            self.properties = {}

        volume = self.dy * self.dx * self.dz
        stack_values = self._get_stack_values()

        return Box(
            self.id,
            self.description,
            volume,
            self.weight,
            stack_values,
            self.properties,
            self.box_item
        )


class Box:
    """A 3D box with dimensions, weight, and possible rotations."""

    @staticmethod
    def new_builder() -> BoxBuilder:
        return BoxBuilder()

    def __init__(
        self,
        id_str: Optional[str],
        description: Optional[str],
        volume: int,
        weight: int,
        stack_values: List[BoxStackValue],
        properties: Dict[str, Any],
        box_item: Optional['BoxItem']
    ):
        self.id = id_str
        self.description = description
        self.volume = volume
        self.weight = weight
        self.stack_values = stack_values
        self.properties = properties
        self.box_item = box_item

        self.minimum_area_value = self._get_minimum_area(stack_values)
        self.maximum_area_value = self._get_maximum_area(stack_values)

        self.minimum_pressure = (weight * 1000) // self.maximum_area_value.get_area()
        self.maximum_pressure = (weight * 1000) // self.minimum_area_value.get_area()

        for bsv in stack_values:
            bsv.set_box(self)

    @staticmethod
    def _get_minimum_area(rotations: List[BoxStackValue]) -> BoxStackValue:
        minimum_area = None
        for bsv in rotations:
            if minimum_area is None or bsv.get_area() < minimum_area.get_area():
                minimum_area = bsv
        return minimum_area

    @staticmethod
    def _get_maximum_area(rotations: List[BoxStackValue]) -> BoxStackValue:
        max_area = None
        for bsv in rotations:
            if max_area is None or bsv.get_area() > max_area.get_area():
                max_area = bsv
        return max_area

    def get_description(self) -> Optional[str]:
        return self.description

    def get_id(self) -> Optional[str]:
        return self.id

    def get_weight(self) -> int:
        return self.weight

    def get_stack_values(self) -> List[BoxStackValue]:
        return self.stack_values

    def get_volume(self) -> int:
        return self.volume

    def get_stack_value(self, index: int) -> BoxStackValue:
        return self.stack_values[index]

    def get_minimum_area(self) -> int:
        return self.minimum_area_value.get_area()

    def get_maximum_area(self) -> int:
        return self.maximum_area_value.get_area()

    def get_minimum_pressure(self) -> int:
        return self.minimum_pressure

    def get_maximum_pressure(self) -> int:
        return self.maximum_pressure

    def fits_inside_container(self, bound: 'Container') -> bool:
        for stack_value in self.get_stack_values():
            if stack_value.fits_inside_3d_container(bound):
                return True
        return False

    def fits_inside(self, dx: int, dy: int, dz: int) -> bool:
        for stack_value in self.get_stack_values():
            if stack_value.fits_inside_3d(dx, dy, dz):
                return True
        return False

    def rotations(self, dx: int, dy: int, dz: int) -> Optional[List[BoxStackValue]]:
        rotations = self.get_stack_values()
        for i, stack_value in enumerate(rotations):
            if stack_value.fits_inside_3d(dx, dy, dz):
                fits_inside = [stack_value]
                for j in range(i + 1, len(rotations)):
                    if rotations[j].fits_inside_3d(dx, dy, dz):
                        fits_inside.append(rotations[j])
                return fits_inside
        return None

    def get_property(self, key: str) -> Any:
        return self.properties.get(key)

    def set_box_item(self, box_item: 'BoxItem'):
        self.box_item = box_item

    def get_box_item(self) -> Optional['BoxItem']:
        return self.box_item

    def clone(self) -> 'Box':
        cloned_stack_values = [sv.clone() for sv in self.stack_values]
        return Box(
            self.id,
            self.description,
            self.volume,
            self.weight,
            cloned_stack_values,
            dict(self.properties),
            self.box_item
        )

    def __str__(self) -> str:
        parts = ["Box"]
        if self.id:
            parts.append(f" {self.id}")
        if self.description:
            parts.append(f" ({self.description})")
        parts.append(f"[weight={self.weight}, rotations={self.stack_values}, volume={self.volume}]")
        return "".join(parts)

    def __repr__(self) -> str:
        return self.__str__()

