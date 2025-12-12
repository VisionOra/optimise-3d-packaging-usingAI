from typing import List, Optional
from .surface import Surface, SurfaceLabel, FRONT, REAR, LEFT, RIGHT, TOP, BOTTOM


class SurfaceRotate:
    def __init__(self, surface: Surface, rotated: bool):
        self.surface = surface
        self.rotated = rotated

    def is_rotated(self) -> bool:
        return self.rotated

    def get_surface(self) -> Surface:
        return self.surface


class RotationBuilder:
    def __init__(self):
        self.sides: List[SurfaceRotate] = []

    def with_front(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(FRONT, False))
        self._with_side(SurfaceRotate(FRONT, True))
        return self

    def with_front_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(FRONT, False))

    def with_front_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(FRONT, True))

    def with_rear(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(REAR, False))
        self._with_side(SurfaceRotate(REAR, True))
        return self

    def with_rear_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(REAR, False))

    def with_rear_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(REAR, True))

    def with_left(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(LEFT, False))
        self._with_side(SurfaceRotate(LEFT, True))
        return self

    def with_left_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(LEFT, False))

    def with_left_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(LEFT, True))

    def with_right(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(RIGHT, False))
        self._with_side(SurfaceRotate(RIGHT, True))
        return self

    def with_right_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(RIGHT, False))

    def with_right_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(RIGHT, True))

    def with_top(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(TOP, False))
        self._with_side(SurfaceRotate(TOP, True))
        return self

    def with_top_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(TOP, False))

    def with_top_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(TOP, True))

    def with_bottom(self) -> 'RotationBuilder':
        self._with_side(SurfaceRotate(BOTTOM, False))
        self._with_side(SurfaceRotate(BOTTOM, True))
        return self

    def with_bottom_at_zero_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(BOTTOM, False))

    def with_bottom_at_ninety_degrees(self) -> 'RotationBuilder':
        return self._with_side(SurfaceRotate(BOTTOM, True))

    def with_side(self, side: Surface, rotate: bool) -> 'RotationBuilder':
        self.sides.append(SurfaceRotate(side, rotate))
        return self

    def _with_side(self, side: SurfaceRotate) -> 'RotationBuilder':
        self.sides.append(side)
        return self

    def build(self) -> 'Rotation':
        return Rotation(self.sides)


class Rotation:
    """Possible ways to place a box; i.e. downwards surfaces."""

    def __init__(self, sides: List[SurfaceRotate]):
        self.surfaces: List[Surface] = [s.get_surface() for s in sides]

        self.top0: Optional[Surface] = None
        self.top90: Optional[Surface] = None
        self.bottom0: Optional[Surface] = None
        self.bottom90: Optional[Surface] = None
        self.left0: Optional[Surface] = None
        self.left90: Optional[Surface] = None
        self.right0: Optional[Surface] = None
        self.right90: Optional[Surface] = None
        self.front0: Optional[Surface] = None
        self.front90: Optional[Surface] = None
        self.rear0: Optional[Surface] = None
        self.rear90: Optional[Surface] = None

        for surface_rotate in sides:
            label = surface_rotate.get_surface().label
            if label == SurfaceLabel.TOP:
                if surface_rotate.is_rotated():
                    self.top90 = surface_rotate.get_surface()
                else:
                    self.top0 = surface_rotate.get_surface()
            elif label == SurfaceLabel.BOTTOM:
                if surface_rotate.is_rotated():
                    self.bottom90 = surface_rotate.get_surface()
                else:
                    self.bottom0 = surface_rotate.get_surface()
            elif label == SurfaceLabel.LEFT:
                if surface_rotate.is_rotated():
                    self.left90 = surface_rotate.get_surface()
                else:
                    self.left0 = surface_rotate.get_surface()
            elif label == SurfaceLabel.RIGHT:
                if surface_rotate.is_rotated():
                    self.right90 = surface_rotate.get_surface()
                else:
                    self.right0 = surface_rotate.get_surface()
            elif label == SurfaceLabel.FRONT:
                if surface_rotate.is_rotated():
                    self.front90 = surface_rotate.get_surface()
                else:
                    self.front0 = surface_rotate.get_surface()
            elif label == SurfaceLabel.REAR:
                if surface_rotate.is_rotated():
                    self.rear90 = surface_rotate.get_surface()
                else:
                    self.rear0 = surface_rotate.get_surface()

    @staticmethod
    def new_builder() -> RotationBuilder:
        return RotationBuilder()

    def is_xy(self) -> bool:
        return self.is_xy0() or self.is_xy90()

    def is_xy0(self) -> bool:
        return self.top0 is not None or self.bottom0 is not None

    def is_xy90(self) -> bool:
        return self.top90 is not None or self.bottom90 is not None

    def is_xz0(self) -> bool:
        return self.front0 is not None or self.rear0 is not None

    def is_xz90(self) -> bool:
        return self.front90 is not None or self.rear90 is not None

    def is_yz0(self) -> bool:
        return self.left0 is not None or self.right0 is not None

    def is_yz90(self) -> bool:
        return self.left90 is not None or self.right90 is not None

    def is_90(self) -> bool:
        return self.is_yz90() or self.is_xy90() or self.is_xz90()

    def is_0(self) -> bool:
        return self.is_yz0() or self.is_xy0() or self.is_xz0()

    def is_xz(self) -> bool:
        return self.is_xz0() or self.is_xz90()

    def is_yz(self) -> bool:
        return self.is_yz0() or self.is_yz90()

    def get_sides(self) -> List[Surface]:
        return self.surfaces

    def get_xy_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy(surfaces)
        return surfaces

    def get_xy0_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy0(surfaces)
        return surfaces

    def get_xy90_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy90(surfaces)
        return surfaces

    def _add_xy(self, surfaces: List[Surface]):
        self._add_xy0(surfaces)
        self._add_xy90(surfaces)

    def _add_xy0(self, surfaces: List[Surface]):
        if self.top0 is not None:
            surfaces.append(self.top0)
        if self.bottom0 is not None:
            surfaces.append(self.bottom0)

    def _add_xy90(self, surfaces: List[Surface]):
        if self.top90 is not None:
            surfaces.append(self.top90)
        if self.bottom90 is not None:
            surfaces.append(self.bottom90)

    def get_xz_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xz(surfaces)
        return surfaces

    def get_xz0_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xz0(surfaces)
        return surfaces

    def get_xz90_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xz90(surfaces)
        return surfaces

    def _add_xz(self, surfaces: List[Surface]):
        self._add_xz0(surfaces)
        self._add_xz90(surfaces)

    def _add_xz0(self, surfaces: List[Surface]):
        if self.front0 is not None:
            surfaces.append(self.front0)
        if self.rear0 is not None:
            surfaces.append(self.rear0)

    def _add_xz90(self, surfaces: List[Surface]):
        if self.front90 is not None:
            surfaces.append(self.front90)
        if self.rear90 is not None:
            surfaces.append(self.rear90)

    def get_yz_and_xz_surfaces_0(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz0(surfaces)
        self._add_xz0(surfaces)
        return surfaces

    def get_yz_and_xz_surfaces_90(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz90(surfaces)
        self._add_xz90(surfaces)
        return surfaces

    def get_yz_and_xz_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz(surfaces)
        self._add_xz(surfaces)
        return surfaces

    def get_xy_and_xz_surfaces_0(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy0(surfaces)
        self._add_xz0(surfaces)
        return surfaces

    def get_xy_and_xz_surfaces_90(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy90(surfaces)
        self._add_xz90(surfaces)
        return surfaces

    def get_xy_and_xz_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy(surfaces)
        self._add_xz(surfaces)
        return surfaces

    def get_xy_and_yz_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy(surfaces)
        self._add_yz(surfaces)
        return surfaces

    def get_xy_and_yz_surfaces_0(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy0(surfaces)
        self._add_yz0(surfaces)
        return surfaces

    def get_xy_and_yz_surfaces_90(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_xy90(surfaces)
        self._add_yz90(surfaces)
        return surfaces

    def get_yz_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz(surfaces)
        return surfaces

    def get_yz0_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz0(surfaces)
        return surfaces

    def get_yz90_surfaces(self) -> List[Surface]:
        surfaces: List[Surface] = []
        self._add_yz90(surfaces)
        return surfaces

    def _add_yz0(self, surfaces: List[Surface]):
        if self.left0 is not None:
            surfaces.append(self.left0)
        if self.right0 is not None:
            surfaces.append(self.right0)

    def _add_yz90(self, surfaces: List[Surface]):
        if self.left90 is not None:
            surfaces.append(self.left90)
        if self.right90 is not None:
            surfaces.append(self.right90)

    def _add_yz(self, surfaces: List[Surface]):
        self._add_yz0(surfaces)
        self._add_yz90(surfaces)


# Predefined rotations
THREE_D = Rotation.new_builder().with_bottom().with_left().with_rear().build()
TWO_D = Rotation.new_builder().with_bottom().build()

