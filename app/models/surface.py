from enum import Enum
from typing import Dict, Any, Optional, List


class SurfaceLabel(str, Enum):
    FRONT = "FRONT"
    REAR = "REAR"
    TOP = "TOP"
    BOTTOM = "BOTTOM"
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class Surface:
    """
    Basically there are up to 6 alternative ways to place a box, i.e. 3 unique sides, each rotated 90 degrees.
    """

    def __init__(self, label: SurfaceLabel, attributes: Optional[Dict[str, Any]] = None):
        self.label = label
        self.attributes = attributes if attributes is not None else {}

    def get_attributes(self) -> Dict[str, Any]:
        return self.attributes

    def get_label(self) -> SurfaceLabel:
        return self.label

    def __str__(self) -> str:
        if not self.attributes:
            return self.label.value
        return f"Surface [label={self.label.value}, attributes={self.attributes}]"

    def __repr__(self) -> str:
        return self.__str__()


# Predefined surfaces
FRONT = Surface(SurfaceLabel.FRONT)
REAR = Surface(SurfaceLabel.REAR)
LEFT = Surface(SurfaceLabel.LEFT)
RIGHT = Surface(SurfaceLabel.RIGHT)
BOTTOM = Surface(SurfaceLabel.BOTTOM)
TOP = Surface(SurfaceLabel.TOP)

DEFAULT_SURFACE: List[Surface] = [BOTTOM, TOP]

