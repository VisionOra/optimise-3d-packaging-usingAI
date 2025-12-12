from __future__ import annotations
from typing import TYPE_CHECKING, List, Optional
import copy

if TYPE_CHECKING:
    from .surface import Surface
    from .box import Box
    from .container import Container


class BoxStackValue:
    """Represents a possible orientation/rotation of a box."""

    def __init__(self, dx: int, dy: int, dz: int, surfaces: Optional[List['Surface']], index: int):
        self.dx = dx  # width
        self.dy = dy  # depth
        self.dz = dz  # height

        self.surfaces = surfaces if surfaces else []

        self.area = dx * dy
        self.volume = self.area * dz

        self.index = index
        self.box: Optional['Box'] = None

    def get_dx(self) -> int:
        return self.dx

    def get_dy(self) -> int:
        return self.dy

    def get_dz(self) -> int:
        return self.dz

    def fits_inside_3d_container(self, dimension: 'Container') -> bool:
        return self.fits_inside_3d(dimension.get_load_dx(), dimension.get_load_dy(), dimension.get_load_dz())

    def fits_inside_3d(self, dx: int, dy: int, dz: int) -> bool:
        return dx >= self.dx and dy >= self.dy and dz >= self.dz

    def fits_inside_2d(self, dx: int, dy: int) -> bool:
        return dx >= self.dx and dy >= self.dy

    def get_area(self) -> int:
        return self.area

    def get_volume(self) -> int:
        return self.volume

    def get_surfaces(self) -> List['Surface']:
        return self.surfaces

    def set_box(self, box: 'Box'):
        self.box = box

    def get_box(self) -> Optional['Box']:
        return self.box

    def get_index(self) -> int:
        return self.index

    def clone(self) -> 'BoxStackValue':
        cloned = BoxStackValue(self.dx, self.dy, self.dz, self.surfaces, self.index)
        cloned.box = self.box
        return cloned

    def __str__(self) -> str:
        return f"BoxStackValue[{self.surfaces} {self.dx}x{self.dy}x{self.dz}]"

    def __repr__(self) -> str:
        return self.__str__()

