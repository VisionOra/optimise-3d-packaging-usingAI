from __future__ import annotations
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..models.placement import Placement

from .simple_point_3d import SimplePoint3D


class DefaultPoint3D(SimplePoint3D):
    """Default 3D point implementation with plane support tracking."""

    def __init__(
        self,
        min_x: int, min_y: int, min_z: int,
        max_x: int, max_y: int, max_z: int,
        xy_plane_support: Optional['Placement'] = None,
        xz_plane_support: Optional['Placement'] = None,
        yz_plane_support: Optional['Placement'] = None
    ):
        super().__init__(min_x, min_y, min_z, max_x, max_y, max_z)
        self.xy_plane_support = xy_plane_support
        self.xz_plane_support = xz_plane_support
        self.yz_plane_support = yz_plane_support

    def is_supported_xy_plane(self, end_x: int = -1, end_y: int = -1) -> bool:
        """Check if supported on XY plane."""
        if self.xy_plane_support is not None:
            if end_x == -1:
                return True
            return (end_x <= self.xy_plane_support.get_absolute_end_x() and 
                    end_y <= self.xy_plane_support.get_absolute_end_y())
        return self.min_z == 0

    def is_supported_xz_plane(self, end_x: int = -1, end_z: int = -1) -> bool:
        """Check if supported on XZ plane."""
        if self.xz_plane_support is not None:
            if end_x == -1:
                return True
            return (end_x <= self.xz_plane_support.get_absolute_end_x() and 
                    end_z <= self.xz_plane_support.get_absolute_end_z())
        return self.min_y == 0

    def is_supported_yz_plane(self, end_y: int = -1, end_z: int = -1) -> bool:
        """Check if supported on YZ plane."""
        if self.yz_plane_support is not None:
            if end_y == -1:
                return True
            return (end_y <= self.yz_plane_support.get_absolute_end_y() and 
                    end_z <= self.yz_plane_support.get_absolute_end_z())
        return self.min_x == 0

    def move_x(self, xx: int, placement: Optional['Placement'] = None) -> 'DefaultPoint3D':
        """Move point in X direction with optional placement support."""
        if placement is not None:
            return DefaultPoint3D(
                xx, self.min_y, self.min_z,
                self.max_x, self.max_y, self.max_z,
                self.xy_plane_support, self.xz_plane_support, placement
            )
        return DefaultPoint3D(
            xx, self.min_y, self.min_z,
            self.max_x, self.max_y, self.max_z
        )

    def move_y(self, yy: int, placement: Optional['Placement'] = None) -> 'DefaultPoint3D':
        """Move point in Y direction with optional placement support."""
        if placement is not None:
            return DefaultPoint3D(
                self.min_x, yy, self.min_z,
                self.max_x, self.max_y, self.max_z,
                self.xy_plane_support, placement, self.yz_plane_support
            )
        return DefaultPoint3D(
            self.min_x, yy, self.min_z,
            self.max_x, self.max_y, self.max_z
        )

    def move_z(self, zz: int, placement: Optional['Placement'] = None) -> 'DefaultPoint3D':
        """Move point in Z direction with optional placement support."""
        if placement is not None:
            return DefaultPoint3D(
                self.min_x, self.min_y, zz,
                self.max_x, self.max_y, self.max_z,
                placement, self.xz_plane_support, self.yz_plane_support
            )
        return DefaultPoint3D(
            self.min_x, self.min_y, zz,
            self.max_x, self.max_y, self.max_z
        )

    def clone_point(self, max_x: int, max_y: int, max_z: int) -> 'DefaultPoint3D':
        return DefaultPoint3D(
            self.min_x, self.min_y, self.min_z,
            max_x, max_y, max_z,
            self.xy_plane_support, self.xz_plane_support, self.yz_plane_support
        )

    def clone(self) -> 'DefaultPoint3D':
        return DefaultPoint3D(
            self.min_x, self.min_y, self.min_z,
            self.max_x, self.max_y, self.max_z,
            self.xy_plane_support, self.xz_plane_support, self.yz_plane_support
        )

