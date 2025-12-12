"""
3D Packing Visualization Module

This module provides functions to generate 3D visualizations of packing results.
"""
import io
from typing import Dict, Any, Optional
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import seaborn as sns


def get_container_dimensions_from_result(result) -> tuple:
    """
    Get container dimensions from a result.
    Uses actual container dimensions if available, otherwise calculates from boxes.
    
    Returns:
        (width, depth, height) tuple
    """
    # Try to get container dimensions from the result
    if hasattr(result, 'container'):
        container = result.container
        if hasattr(container, 'dx') and container.dx is not None:
            return container.dx, container.dy, container.dz
        # Try dict access
        if isinstance(container, dict) and container.get("dx") is not None:
            return container["dx"], container["dy"], container["dz"]
    elif isinstance(result, dict):
        container = result.get("container", {})
        if container.get("dx") is not None:
            return container["dx"], container["dy"], container["dz"]
    
    # Fallback: calculate from boxes if container dimensions not available
    max_x = 0
    max_y = 0
    max_z = 0
    
    # Handle both dict and Pydantic model
    if hasattr(result, 'boxes'):
        boxes = result.boxes
    else:
        boxes = result.get("boxes", [])
    
    for box in boxes:
        # Handle both dict and Pydantic model
        if hasattr(box, 'x'):
            x_end = box.x + box.dx
            y_end = box.y + box.dy
            z_end = box.z + box.dz
        else:
            x_end = box["x"] + box["dx"]
            y_end = box["y"] + box["dy"]
            z_end = box["z"] + box["dz"]
        
        max_x = max(max_x, x_end)
        max_y = max(max_y, y_end)
        max_z = max(max_z, z_end)
    
    # Add some padding for visualization
    padding = 2
    return max_x + padding, max_y + padding, max_z + padding


def create_box_vertices(box_data) -> np.ndarray:
    """
    Create vertices for a box for matplotlib visualization.
    
    Args:
        box_data: Dict or Pydantic model with x, y, z, dx, dy, dz attributes
    
    Returns:
        Array of vertices (8 corners of the box)
    """
    # Handle both dict and Pydantic model
    if hasattr(box_data, 'x'):
        x, y, z = box_data.x, box_data.y, box_data.z
        dx, dy, dz = box_data.dx, box_data.dy, box_data.dz
    else:
        x, y, z = box_data["x"], box_data["y"], box_data["z"]
        dx, dy, dz = box_data["dx"], box_data["dy"], box_data["dz"]
    
    # Define the 8 vertices of the box
    vertices = np.array([
        [x, y, z],           # 0: bottom-front-left
        [x+dx, y, z],      # 1: bottom-front-right
        [x+dx, y+dy, z],   # 2: bottom-back-right
        [x, y+dy, z],      # 3: bottom-back-left
        [x, y, z+dz],      # 4: top-front-left
        [x+dx, y, z+dz],   # 5: top-front-right
        [x+dx, y+dy, z+dz], # 6: top-back-right
        [x, y+dy, z+dz]    # 7: top-back-left
    ])
    
    return vertices


def create_box_faces(vertices: np.ndarray) -> list:
    """
    Create faces for a box from vertices.
    
    Returns:
        List of face vertex arrays
    """
    # Define the 6 faces of the box
    faces = [
        [vertices[0], vertices[1], vertices[5], vertices[4]],  # front
        [vertices[2], vertices[3], vertices[7], vertices[6]],  # back
        [vertices[0], vertices[3], vertices[7], vertices[4]],  # left
        [vertices[1], vertices[2], vertices[6], vertices[5]],  # right
        [vertices[0], vertices[1], vertices[2], vertices[3]],  # bottom
        [vertices[4], vertices[5], vertices[6], vertices[7]]   # top
    ]
    return faces


def generate_visualization(response_data: Dict[str, Any]) -> bytes:
    """
    Generate a 3D PNG visualization from packing response.
    
    Args:
        response_data: Dictionary or PackResponse object containing the API response
        
    Returns:
        PNG image bytes
    """
    # Handle both dict and Pydantic model
    if hasattr(response_data, 'status'):
        status = response_data.status
        results = response_data.results
    else:
        status = response_data.get("status")
        results = response_data.get("results", [])
    
    if status != 200:
        raise ValueError(f"Packing was not successful. Status: {status}")
    
    if not results:
        raise ValueError("No packing results found.")
    
    # Calculate max dimensions across all containers for axis limits
    max_width = 0
    max_depth = 0
    max_height = 0
    
    for result in results:
        width, depth, height = get_container_dimensions_from_result(result)
        max_width = max(max_width, width)
        max_depth = max(max_depth, depth)
        max_height = max(max_height, height)
    
    # Set seaborn style for better aesthetics
    sns.set_style("whitegrid")
    sns.set_palette("husl")
    
    # Create matplotlib 3D plot with seaborn styling
    fig = plt.figure(figsize=(14, 11))
    fig.patch.set_facecolor('white')
    ax = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('white')
    
    # Container frame styling
    container_alpha = 0.2
    bottom_color = sns.color_palette("Greys", 3)[1]
    edge_color = sns.color_palette("dark", 1)[0]
    
    # Add all boxes - using seaborn color palette
    box_count = 0
    colors = sns.color_palette("husl", 20)  # Seaborn color palette
    
    # Draw containers and boxes together
    container_offset_x = 0
    container_offsets = []  # Store offsets for each container
    
    for result_idx, result in enumerate(results):
        # Get container dimensions for this specific result
        width, depth, height = get_container_dimensions_from_result(result)
        container_offsets.append(container_offset_x)
        
        # Container bottom
        bottom = Poly3DCollection([[
            [container_offset_x, 0, 0], 
            [container_offset_x + width, 0, 0], 
            [container_offset_x + width, depth, 0], 
            [container_offset_x, depth, 0]
        ]], alpha=container_alpha, facecolor=bottom_color, 
        edgecolor=edge_color, linewidth=2.5)
        ax.add_collection3d(bottom)
        
        # Container top
        top = Poly3DCollection([[
            [container_offset_x, 0, height], 
            [container_offset_x + width, 0, height], 
            [container_offset_x + width, depth, height], 
            [container_offset_x, depth, height]
        ]], alpha=container_alpha, facecolor=bottom_color, 
        edgecolor=edge_color, linewidth=2.5)
        ax.add_collection3d(top)
        
        # Container edges (4 vertical lines)
        edges = [
            [[container_offset_x, 0, 0], [container_offset_x, 0, height]],           # front-left
            [[container_offset_x + width, 0, 0], [container_offset_x + width, 0, height]],   # front-right
            [[container_offset_x + width, depth, 0], [container_offset_x + width, depth, height]],  # back-right
            [[container_offset_x, depth, 0], [container_offset_x, depth, height]]   # back-left
        ]
        for edge in edges:
            ax.plot3D(*zip(*edge), color=edge_color, linewidth=2.5)
        
        # Get boxes for this container
        # Get container dimensions for this specific result
        result_width, result_depth, result_height = get_container_dimensions_from_result(result)
        
        if hasattr(result, 'boxes'):
            boxes = result.boxes
            container_id = result.container.id if hasattr(result.container, 'id') else 'unknown'
        else:
            boxes = result.get("boxes", [])
            container_id = result.get("container", {}).get("id", "unknown")
        
        for idx, box_data in enumerate(boxes):
            if hasattr(box_data, 'id'):
                box_id = box_data.id or f"box_{box_count}"
                x, y, z = box_data.x, box_data.y, box_data.z
                dx, dy, dz = box_data.dx, box_data.dy, box_data.dz
            else:
                box_id = box_data.get("id", f"box_{box_count}")
                x, y, z = box_data["x"], box_data["y"], box_data["z"]
                dx, dy, dz = box_data["dx"], box_data["dy"], box_data["dz"]
            
            # Adjust box position for container offset (if multiple containers)
            adjusted_x = x + container_offset_x
            
            # Create box data with adjusted position
            adjusted_box_data = {
                "x": adjusted_x,
                "y": y,
                "z": z,
                "dx": dx,
                "dy": dy,
                "dz": dz
            }
            
            # Get box vertices and faces
            vertices = create_box_vertices(adjusted_box_data)
            faces = create_box_faces(vertices)
            
            # Get color for this box from seaborn palette
            box_color = colors[box_count % len(colors)]
            box_color_rgba = (*box_color, 0.75)  # Add alpha for transparency
            
            # Draw box with seaborn-styled colors
            box_collection = Poly3DCollection(
                faces,
                facecolor=box_color_rgba,
                edgecolor=sns.color_palette("dark", 1)[0],
                linewidth=2,
                alpha=0.75
            )
            ax.add_collection3d(box_collection)
            
            # Add label with seaborn styling (using adjusted position)
            center_x = adjusted_x + dx / 2
            center_y = y + dy / 2
            center_z = z + dz / 2
            ax.text(center_x, center_y, center_z, box_id, 
                   fontsize=10, fontweight='bold', 
                   color=sns.color_palette("dark", 1)[0],
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8, edgecolor='none'))
            
            box_count += 1
        
        # Update offset for next container (with 2 unit gap)
        container_offset_x += width + 2
    
    # Set labels with seaborn styling
    label_color = sns.color_palette("dark", 1)[0]
    ax.set_xlabel('X (Width)', fontsize=12, fontweight='bold', color=label_color)
    ax.set_ylabel('Y (Depth)', fontsize=12, fontweight='bold', color=label_color)
    ax.set_zlabel('Z (Height)', fontsize=12, fontweight='bold', color=label_color)
    
    # Set title with seaborn styling
    ax.set_title('3D Bin Packing Visualization', fontsize=16, fontweight='bold', 
                color=sns.color_palette("dark", 1)[0], pad=20)
    
    # Style the axes with seaborn colors
    ax.tick_params(colors=label_color, labelsize=10)
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor('white')
    ax.yaxis.pane.set_edgecolor('white')
    ax.zaxis.pane.set_edgecolor('white')
    ax.grid(True, alpha=0.3, color=sns.color_palette("gray", 1)[0])
    
    # Calculate total width including all containers and gaps
    total_width = container_offset_x - 2 if len(results) > 1 else max_width  # Subtract last gap if multiple containers
    
    # Set axis limits
    ax.set_xlim(0, max(total_width, max_width))
    ax.set_ylim(0, max_depth)
    ax.set_zlim(0, max_height)
    
    # Set equal aspect ratio
    max_range = max(total_width, max_depth, max_height)
    if max_range > 0:
        ax.set_box_aspect([total_width/max_range, max_depth/max_range, max_height/max_range])
    
    # Adjust viewing angle for better visualization
    ax.view_init(elev=25, azim=45)
    
    # Save to bytes buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=200, bbox_inches='tight', 
                facecolor='white', edgecolor='none', pad_inches=0.2)
    buf.seek(0)
    png_bytes = buf.read()
    buf.close()
    plt.close()
    
    return png_bytes

