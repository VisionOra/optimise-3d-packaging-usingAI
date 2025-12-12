"""
3D Bin Container Packing - FastAPI Implementation

This is a Python/FastAPI implementation of the 3D bin packing algorithm.
It provides the same functionality as the Java/Maven version.
"""
from typing import List, Optional
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from .schemas import (
    PackRequest, PackResponse, PackResultSchema,
    PackedContainerSchema, PackedBoxSchema, SurfaceType
)
from .models.box import Box
from .models.box_item import BoxItem
from .models.container import Container
from .models.container_item import ContainerItem
from .models.rotation import Rotation, TWO_D, THREE_D
from .packager.plain_packager import PlainPackager
from .packager.laff_packager import LargestAreaFitFirstPackager
from .packager.brute_force_packager import BruteForcePackager
from .visualization import generate_visualization


app = FastAPI(
    title="3D Bin Container Packing API",
    description="""
    API for 3D rectangular bin packing.
    
    This library does 3D rectangular bin packing; it attempts to match a set of 3D items 
    to one or more in a set of 3D containers.
    
    ## Features
    - Short and predictable calculation time
    - Fairly good use of container space
    - Brute-force support for low number of boxes (ideal for small orders)
    - Multiple packager algorithms: Plain, LAFF, BruteForce
    """,
    version="4.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def build_rotation(surfaces: Optional[List[SurfaceType]]) -> Rotation:
    """Build rotation from surface types."""
    if surfaces is None or not surfaces:
        return TWO_D

    if SurfaceType.ALL in surfaces:
        return THREE_D

    builder = Rotation.new_builder()

    for surface in surfaces:
        if surface == SurfaceType.FRONT:
            builder.with_front()
        elif surface == SurfaceType.FRONT_AT_ZERO_DEGREES:
            builder.with_front_at_zero_degrees()
        elif surface == SurfaceType.FRONT_AT_NINETY_DEGREES:
            builder.with_front_at_ninety_degrees()
        elif surface == SurfaceType.REAR:
            builder.with_rear()
        elif surface == SurfaceType.REAR_AT_ZERO_DEGREES:
            builder.with_rear_at_zero_degrees()
        elif surface == SurfaceType.REAR_AT_NINETY_DEGREES:
            builder.with_rear_at_ninety_degrees()
        elif surface == SurfaceType.LEFT:
            builder.with_left()
        elif surface == SurfaceType.LEFT_AT_ZERO_DEGREES:
            builder.with_left_at_zero_degrees()
        elif surface == SurfaceType.LEFT_AT_NINETY_DEGREES:
            builder.with_left_at_ninety_degrees()
        elif surface == SurfaceType.RIGHT:
            builder.with_right()
        elif surface == SurfaceType.RIGHT_AT_ZERO_DEGREES:
            builder.with_right_at_zero_degrees()
        elif surface == SurfaceType.RIGHT_AT_NINETY_DEGREES:
            builder.with_right_at_ninety_degrees()
        elif surface == SurfaceType.TOP:
            builder.with_top()
        elif surface == SurfaceType.TOP_AT_ZERO_DEGREES:
            builder.with_top_at_zero_degrees()
        elif surface == SurfaceType.TOP_AT_NINETY_DEGREES:
            builder.with_top_at_ninety_degrees()
        elif surface == SurfaceType.BOTTOM:
            builder.with_bottom()
        elif surface == SurfaceType.BOTTOM_AT_ZERO_DEGREES:
            builder.with_bottom_at_zero_degrees()
        elif surface == SurfaceType.BOTTOM_AT_NINETY_DEGREES:
            builder.with_bottom_at_ninety_degrees()

    return builder.build()


def convert_box_items(box_items_schema) -> List[BoxItem]:
    """Convert schema box items to internal model."""
    result = []
    for i, item_schema in enumerate(box_items_schema):
        box_schema = item_schema.box
        
        rotation = build_rotation(box_schema.surfaces)
        
        box = (Box.new_builder()
               .with_id(box_schema.id)
               .with_description(box_schema.description)
               .with_size(box_schema.dx, box_schema.dy, box_schema.dz)
               .with_weight(box_schema.weight)
               .with_rotation(rotation)
               .build())
        
        box_item = BoxItem(box, item_schema.count, i)
        result.append(box_item)
    
    return result


def convert_container_items(container_items_schema) -> List[ContainerItem]:
    """Convert schema container items to internal model."""
    result = []
    for container_schema in container_items_schema:
        c = container_schema.container
        
        builder = (Container.new_builder()
                   .with_id(c.id)
                   .with_description(c.description)
                   .with_size(c.dx, c.dy, c.dz)
                   .with_max_load_weight(c.maxLoadWeight)
                   .with_empty_weight(c.emptyWeight))
        
        if c.loadDx is not None and c.loadDy is not None and c.loadDz is not None:
            builder.with_load_size(c.loadDx, c.loadDy, c.loadDz)
        
        container = builder.build()
        container_item = ContainerItem(container, container_schema.count)
        result.append(container_item)
    
    return result


def get_packager(packagers_schema):
    """Get the appropriate packager based on configuration."""
    if packagers_schema:
        for p in packagers_schema:
            if p.id:
                packager_id = p.id.lower()
                if packager_id == "bruteforce" or packager_id == "brute_force":
                    return BruteForcePackager.new_builder().build()
                elif packager_id == "laff" or packager_id == "largestareafit":
                    return LargestAreaFitFirstPackager.new_builder().build()
                elif packager_id == "plain":
                    return PlainPackager.new_builder().build()
    
    # Default to LAFF
    return LargestAreaFitFirstPackager.new_builder().build()


def convert_result_to_schema(containers: List[Container]) -> List[PackResultSchema]:
    """Convert internal container results to response schema."""
    results = []
    
    for container in containers:
        packed_boxes = []
        
        for placement in container.get_stack().get_placements():
            stack_value = placement.get_stack_value()
            box = stack_value.get_box()
            
            # Determine surface based on rotation
            surface = None
            if stack_value.get_surfaces():
                first_surface = stack_value.get_surfaces()[0]
                surface_label = first_surface.get_label().value.lower()
                try:
                    surface = SurfaceType(surface_label)
                except ValueError:
                    surface = None
            
            packed_box = PackedBoxSchema(
                id=box.get_id(),
                x=placement.get_absolute_x(),
                y=placement.get_absolute_y(),
                z=placement.get_absolute_z(),
                dx=stack_value.get_dx(),
                dy=stack_value.get_dy(),
                dz=stack_value.get_dz(),
                surface=surface
            )
            packed_boxes.append(packed_box)
        
        packed_container = PackedContainerSchema(
            id=container.get_id(),
            weight=container.get_weight(),
            dx=container.get_load_dx(),
            dy=container.get_load_dy(),
            dz=container.get_load_dz()
        )
        
        results.append(PackResultSchema(
            container=packed_container,
            boxes=packed_boxes
        ))
    
    return results


@app.post("/pack", response_model=PackResponse)
async def pack(request: PackRequest) -> PackResponse:
    """
    Pack boxes into containers.
    
    This endpoint attempts to fit the given boxes into the available containers
    using the specified or default packing algorithm.
    """
    start_time = int(time.time() * 1000)
    
    try:
        # Convert input
        box_items = convert_box_items(request.boxItems)
        container_items = convert_container_items(request.containerItems)
        
        if not box_items:
            return PackResponse(
                status=400,
                message="No box items provided",
                duration=int(time.time() * 1000) - start_time,
                results=[]
            )
        
        if not container_items:
            return PackResponse(
                status=400,
                message="No container items provided",
                duration=int(time.time() * 1000) - start_time,
                results=[]
            )
        
        # Get packager
        packager = get_packager(request.packagers)
        
        # Calculate deadline
        deadline = None
        if request.deadline is not None:
            deadline = request.deadline
        elif request.maxDuration is not None:
            deadline = start_time + request.maxDuration
        
        # Determine max containers
        max_containers = request.maxContainers if request.maxContainers else 100
        
        # Pack
        result = packager.pack(container_items, box_items, max_containers, deadline)
        
        duration = int(time.time() * 1000) - start_time
        
        if result.is_success():
            return PackResponse(
                status=200,
                message="Packing successful",
                duration=duration,
                results=convert_result_to_schema(result.get_containers())
            )
        else:
            return PackResponse(
                status=500,
                message="Could not pack all items" if not result.is_timeout() else "Packing timed out",
                duration=duration,
                results=[]
            )
    
    except Exception as e:
        duration = int(time.time() * 1000) - start_time
        return PackResponse(
            status=500,
            message=str(e),
            duration=duration,
            results=[]
        )


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "3D Bin Container Packing API",
        "version": "4.0.0",
        "description": "3D rectangular bin packing service",
        "endpoints": {
            "/pack": "POST - Pack boxes into containers",
            "/visualize": "POST - Generate 3D PNG visualization from pack response",
            "/health": "GET - Health check",
            "/docs": "GET - OpenAPI documentation"
        }
    }


@app.post("/visualize")
async def visualize(response: PackResponse) -> Response:
    """
    Generate a 3D PNG visualization from a packing response.
    
    This endpoint takes the response from the /pack endpoint and generates
    a 3D visualization showing the container with all boxes arranged according
    to their positions.
    
    Args:
        response: PackResponse from the /pack endpoint
        
    Returns:
        PNG image as bytes with content-type image/png
    """
    try:
        png_bytes = generate_visualization(response)
        return Response(
            content=png_bytes,
            media_type="image/png",
            headers={
                "Content-Disposition": "inline; filename=packing_visualization.png"
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating visualization: {str(e)}")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

