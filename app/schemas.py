"""Pydantic schemas for API request/response models."""
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class SurfaceType(str, Enum):
    """Surface types for box rotation."""
    FRONT = "front"
    FRONT_AT_ZERO_DEGREES = "frontAtZeroDegrees"
    FRONT_AT_NINETY_DEGREES = "frontAtNinetyDegrees"
    REAR = "rear"
    REAR_AT_ZERO_DEGREES = "rearAtZeroDegrees"
    REAR_AT_NINETY_DEGREES = "rearAtNinetyDegrees"
    LEFT = "left"
    LEFT_AT_ZERO_DEGREES = "leftAtZeroDegrees"
    LEFT_AT_NINETY_DEGREES = "leftAtNinetyDegrees"
    RIGHT = "right"
    RIGHT_AT_ZERO_DEGREES = "rightAtZeroDegrees"
    RIGHT_AT_NINETY_DEGREES = "rightAtNinetyDegrees"
    TOP = "top"
    TOP_AT_ZERO_DEGREES = "topAtZeroDegrees"
    TOP_AT_NINETY_DEGREES = "topAtNinetyDegrees"
    BOTTOM = "bottom"
    BOTTOM_AT_ZERO_DEGREES = "bottomAtZeroDegrees"
    BOTTOM_AT_NINETY_DEGREES = "bottomAtNinetyDegrees"
    ALL = "all"


class BoxSchema(BaseModel):
    """Schema for a box."""
    id: Optional[str] = None
    description: Optional[str] = None
    dx: int = Field(..., description="Width of the box")
    dy: int = Field(..., description="Depth of the box")
    dz: int = Field(..., description="Height of the box")
    weight: int = Field(..., description="Weight of the box")
    surfaces: Optional[List[SurfaceType]] = Field(
        default=None,
        description="Allowed surfaces for placement (rotation constraints)"
    )


class BoxItemSchema(BaseModel):
    """Schema for a box item (box with count)."""
    box: BoxSchema
    count: int = Field(default=1, description="Number of boxes of this type")


class ContainerSchema(BaseModel):
    """Schema for a container."""
    id: Optional[str] = None
    description: Optional[str] = None
    dx: int = Field(..., description="External width")
    dy: int = Field(..., description="External depth")
    dz: int = Field(..., description="External height")
    loadDx: Optional[int] = Field(default=None, description="Internal load width")
    loadDy: Optional[int] = Field(default=None, description="Internal load depth")
    loadDz: Optional[int] = Field(default=None, description="Internal load height")
    maxLoadWeight: int = Field(..., description="Maximum load weight")
    emptyWeight: int = Field(default=0, description="Empty container weight")


class ContainerItemSchema(BaseModel):
    """Schema for a container item (container with count)."""
    container: ContainerSchema
    count: int = Field(default=2147483647, description="Number of containers available")


class PackagerSchema(BaseModel):
    """Schema for packager configuration."""
    id: Optional[str] = Field(default=None, description="Packager identifier (plain, laff, bruteforce)")
    maxDurationInPercent: Optional[int] = Field(default=None, description="Max duration as percentage")


class PackRequest(BaseModel):
    """Request schema for packing operation."""
    deadline: Optional[int] = Field(default=None, description="Deadline timestamp in milliseconds")
    maxContainers: Optional[int] = Field(default=None, description="Maximum number of containers to use")
    maxDuration: Optional[int] = Field(default=None, description="Maximum duration in milliseconds")
    containerItems: List[ContainerItemSchema] = Field(..., description="Available containers")
    boxItems: List[BoxItemSchema] = Field(..., description="Boxes to pack")
    packagers: Optional[List[PackagerSchema]] = Field(default=None, description="Packager configurations")


class PackedContainerSchema(BaseModel):
    """Schema for a packed container result."""
    id: Optional[str] = None
    weight: int = Field(..., description="Total weight of container with contents")
    dx: Optional[int] = Field(default=None, description="Container width (load dimension)")
    dy: Optional[int] = Field(default=None, description="Container depth (load dimension)")
    dz: Optional[int] = Field(default=None, description="Container height (load dimension)")


class PackedBoxSchema(BaseModel):
    """Schema for a packed box placement."""
    id: Optional[str] = None
    x: int = Field(..., description="X coordinate of placement")
    y: int = Field(..., description="Y coordinate of placement")
    z: int = Field(..., description="Z coordinate of placement")
    dx: int = Field(..., description="Width at placement")
    dy: int = Field(..., description="Depth at placement")
    dz: int = Field(..., description="Height at placement")
    surface: Optional[SurfaceType] = None


class PackResultSchema(BaseModel):
    """Schema for a single pack result (one container)."""
    container: PackedContainerSchema
    boxes: List[PackedBoxSchema]


class PackResponse(BaseModel):
    """Response schema for packing operation."""
    status: int = Field(..., description="Status code (200=success, 500=failure)")
    message: Optional[str] = Field(default=None, description="Status message")
    duration: int = Field(..., description="Duration in milliseconds")
    results: List[PackResultSchema] = Field(default_factory=list, description="Pack results")

