# 3D Bin Container Packing API

A comprehensive FastAPI-based solution for 3D rectangular bin packing optimization. This system efficiently packs 3D boxes into containers using advanced algorithms and mathematical models to maximize space utilization while respecting weight and dimensional constraints.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Request/Response Formats](#requestresponse-formats)
- [Algorithms](#algorithms)
- [Mathematics & Algorithms](#mathematics--algorithms)
- [Codebase Structure](#codebase-structure)
- [Workflow](#workflow)
- [Examples](#examples)
- [Visualization](#visualization)
- [Performance Considerations](#performance-considerations)

---

## Overview

This API solves the 3D bin packing problem: given a set of 3D rectangular boxes and containers, find an optimal arrangement that minimizes the number of containers used while respecting all constraints (dimensions, weight, rotation rules).

**Key Capabilities:**
- Multiple packing algorithms (LAFF, Plain, Brute Force)
- Support for box rotations and surface constraints
- Weight and volume constraint validation
- Real-time visualization generation
- Extensible architecture for custom algorithms

---

## Features

- **Multiple Packing Algorithms**: Choose from LAFF (default), Plain, or Brute Force based on your needs
- **Box Rotation Support**: Automatic rotation handling with configurable surface constraints
- **Weight & Volume Constraints**: Validates both weight and volume limits
- **Extreme Points Algorithm**: Efficient free space tracking using advanced point calculation
- **3D Visualization**: Generate PNG visualizations of packing results
- **RESTful API**: Clean, well-documented API with OpenAPI/Swagger support
- **Type Safety**: Full Pydantic validation for requests and responses
- **CORS Support**: Cross-origin requests enabled for web applications

---

## Architecture

### System Architecture

```
┌─────────────────┐
│   Client/User   │
└────────┬────────┘
         │ HTTP Request
         ▼
┌─────────────────────────────────┐
│      FastAPI Application        │
│  ┌───────────────────────────┐  │
│  │   Request Validation      │  │
│  │   (Pydantic Schemas)      │  │
│  └───────────┬───────────────┘  │
│              ▼                   │
│  ┌───────────────────────────┐  │
│  │   Schema → Model          │  │
│  │   Conversion              │  │
│  └───────────┬───────────────┘  │
│              ▼                   │
│  ┌───────────────────────────┐  │
│  │   Packager Selection      │  │
│  │   (LAFF/Plain/BruteForce)│  │
│  └───────────┬───────────────┘  │
│              ▼                   │
│  ┌───────────────────────────┐  │
│  │   Packing Algorithm       │  │
│  │   + Point Calculator      │  │
│  └───────────┬───────────────┘  │
│              ▼                   │
│  ┌───────────────────────────┐  │
│  │   Result Conversion       │  │
│  │   (Model → Schema)        │  │
│  └───────────┬───────────────┘  │
└──────────────┼──────────────────┘
               │ HTTP Response
               ▼
┌─────────────────┐
│   Client/User   │
└─────────────────┘
```

### Component Layers

1. **API Layer** (`app/main.py`): FastAPI endpoints, request/response handling
2. **Schema Layer** (`app/schemas.py`): Pydantic models for validation
3. **Model Layer** (`app/models/`): Core domain objects (Box, Container, Placement, etc.)
4. **Algorithm Layer** (`app/packager/`): Packing algorithms implementation
5. **Point Calculation Layer** (`app/points/`): Extreme points algorithm for free space tracking
6. **Visualization Layer** (`app/visualization.py`): 3D PNG generation

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd 3d-bin-container-packing
   ```

2. **Create a virtual environment:**
   ```bash
   cd python-api
   python3 -m venv packvenv
   source packvenv/bin/activate  # On Windows: packvenv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation:**
   ```bash
   python -c "import fastapi, uvicorn; print('Installation successful')"
   ```

---

## Quick Start

### Running the Server

```bash
# Activate virtual environment
source packvenv/bin/activate

# Run the server
python run.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Basic Usage Example

```bash
curl -X POST "http://localhost:8000/pack" \
  -H "Content-Type: application/json" \
  -d '{
    "containerItems": [{
      "container": {
        "id": "container-1",
        "dx": 10,
        "dy": 10,
        "dz": 10,
        "maxLoadWeight": 100,
        "emptyWeight": 1
      },
      "count": 1
    }],
    "boxItems": [{
      "box": {
        "id": "box-1",
        "dx": 5,
        "dy": 5,
        "dz": 5,
        "weight": 10
      },
      "count": 1
    }]
  }'
```

---

## API Endpoints

### `POST /pack`

Packs boxes into containers using the specified algorithm.

**Request Body:** See [Request Format](#request-format) below

**Response:** See [Response Format](#response-format) below

**Status Codes:**
- `200`: Packing successful
- `400`: Invalid request (missing boxes/containers)
- `500`: Packing failed or timed out

### `POST /visualize`

Generates a 3D PNG visualization from a packing response.

**Request Body:** PackResponse (same format as `/pack` response)

**Response:** PNG image (Content-Type: image/png)

**Example:**
```bash
curl -X POST "http://localhost:8000/visualize" \
  -H "Content-Type: application/json" \
  -d @pack_response.json \
  --output visualization.png
```

### `GET /`

Returns API information and available endpoints.

### `GET /health`

Health check endpoint.

### `GET /docs`

Interactive API documentation (Swagger UI).

### `GET /redoc`

Alternative API documentation (ReDoc).

---

## Request/Response Formats

### Request Format

#### PackRequest Schema

```json
{
  "containerItems": [
    {
      "container": {
        "id": "string (optional)",
        "description": "string (optional)",
        "dx": 10,                    // External width
        "dy": 10,                    // External depth
        "dz": 10,                    // External height
        "loadDx": 9,                 // Internal load width (optional, defaults to dx)
        "loadDy": 9,                 // Internal load depth (optional, defaults to dy)
        "loadDz": 9,                 // Internal load height (optional, defaults to dz)
        "maxLoadWeight": 100,        // Maximum load weight
        "emptyWeight": 1             // Empty container weight
      },
      "count": 10                    // Number of containers available
    }
  ],
  "boxItems": [
    {
      "box": {
        "id": "string (optional)",
        "description": "string (optional)",
        "dx": 5,                     // Width
        "dy": 5,                     // Depth
        "dz": 5,                     // Height
        "weight": 10,                // Weight
        "surfaces": ["bottom"]       // Allowed surfaces (optional)
      },
      "count": 5                     // Number of boxes of this type
    }
  ],
  "packagers": [                     // Optional, defaults to LAFF
    {
      "id": "laff",                  // "laff", "plain", or "bruteforce"
      "maxDurationInPercent": null
    }
  ],
  "maxContainers": 10,               // Optional, default: 100
  "maxDuration": 5000,               // Optional, milliseconds
  "deadline": 1234567890             // Optional, timestamp in milliseconds
}
```

#### Surface Types

Boxes can be constrained to specific surfaces for placement:

- `"bottom"` - Can only be placed on bottom surface
- `"top"` - Can only be placed on top surface
- `"front"`, `"rear"`, `"left"`, `"right"` - Side surfaces
- `"frontAtZeroDegrees"`, `"frontAtNinetyDegrees"` - Front with rotation
- `"all"` - All rotations allowed (3D rotation)
- `null` or omitted - Default 2D rotation (only bottom/top)

### Response Format

#### PackResponse Schema

```json
{
  "status": 200,
  "message": "Packing successful",
  "duration": 15,                    // Duration in milliseconds
  "results": [
    {
      "container": {
        "id": "container-1",
        "weight": 51,                // Total weight (empty + contents)
        "dx": 10,                    // Container width
        "dy": 10,                    // Container depth
        "dz": 10                     // Container height
      },
      "boxes": [
        {
          "id": "box-1",
          "x": 0,                    // X coordinate
          "y": 0,                    // Y coordinate
          "z": 0,                    // Z coordinate
          "dx": 5,                   // Width at this placement
          "dy": 5,                   // Depth at this placement
          "dz": 5,                   // Height at this placement
          "surface": "bottom"        // Surface used for placement
        }
      ]
    }
  ]
}
```

---

## Algorithms

### 1. LAFF (Largest Area Fit First) - Default

**Best for:** General-purpose packing, most scenarios

**How it works:**
1. Sorts boxes by ground area (dx × dy) in descending order
2. Places the box with the largest area first
3. Creates a "level" with the height of the first box
4. Fills the level horizontally, prioritizing boxes that fill the full remaining height
5. Starts a new level when the current level is full
6. Within each level, boxes are placed to minimize wasted space

**Advantages:**
- Good space utilization
- Predictable execution time
- Handles most real-world scenarios well

**Complexity:** O(n² × m) where n = number of boxes, m = number of points

### 2. Plain Packager

**Best for:** Simple scenarios, when you want the fastest algorithm

**How it works:**
1. Sorts boxes by volume in descending order
2. For each box, finds the point with the lowest Z-coordinate
3. Places the box at that point
4. Updates available points using the extreme points algorithm
5. Repeats until all boxes are placed or no more fit

**Advantages:**
- Fastest algorithm
- Simple logic
- Good for uniform box sizes

**Complexity:** O(n² × m)

### 3. Brute Force Packager

**Best for:** Small number of boxes (≤10), when optimal solution is critical

**How it works:**
1. Generates all permutations of boxes
2. For each permutation, tries all possible rotations
3. Recursively tries all placement combinations
4. Tracks the best solution (most boxes packed)
5. Returns the optimal arrangement

**Advantages:**
- Finds optimal solution (if time permits)
- Best space utilization for small problems

**Disadvantages:**
- Exponential complexity: O(n! × r^n × m)
- Only suitable for ≤10 boxes
- Can timeout on larger problems

**Complexity:** O(n! × r^n × m) where r = average rotations per box

---

## Mathematics & Algorithms

### Extreme Points Algorithm

The system uses an **Extreme Points** approach to track available free space in 3D containers. This is more efficient than grid-based methods.

#### Point Representation

A **Point** represents a 3D free space region:

```
Point(min_x, min_y, min_z, max_x, max_y, max_z)
```

**Dimensions:**
```
dx = max_x - min_x + 1
dy = max_y - min_y + 1
dz = max_z - min_z + 1
```

**Calculations:**
```
Area (XY plane) = dx × dy
Volume = dx × dy × dz
```

#### Initial Point

When a container is initialized:
```
Point(0, 0, 0, container_max_x, container_max_y, container_max_z)
```

#### Point Generation After Placement

When a box is placed at point `P` with dimensions `(box_dx, box_dy, box_dz)`:

**Placement boundaries:**
```
placement_end_x = point.min_x + box_dx - 1
placement_end_y = point.min_y + box_dy - 1
placement_end_z = point.min_z + box_dz - 1
```

**New extreme points are created:**

1. **X-direction point** (if `placement_end_x + 1 ≤ container_max_x`):
   ```
   New Point:
     min_x = placement_end_x + 1
     min_y = source_point.min_y
     min_z = source_point.min_z
     max_x = container_max_x
     max_y = container_max_y
     max_z = container_max_z
   ```

2. **Y-direction point** (if `placement_end_y + 1 ≤ container_max_y`):
   ```
   New Point:
     min_x = source_point.min_x
     min_y = placement_end_y + 1
     min_z = source_point.min_z
     max_x = container_max_x
     max_y = container_max_y
     max_z = container_max_z
   ```

3. **Z-direction point** (if `placement_end_z + 1 ≤ container_max_z`):
   ```
   New Point:
     min_x = source_point.min_x
     min_y = source_point.min_y
     min_z = placement_end_z + 1
     max_x = container_max_x
     max_y = container_max_y
     max_z = container_max_z
   ```

#### Overlap Detection

A point overlaps a placement if:
```
NOT (
    placement_end_x < point.min_x OR
    placement.min_x > point.max_x OR
    placement_end_y < point.min_y OR
    placement.min_y > point.max_y OR
    placement_end_z < point.min_z OR
    placement.min_z > point.max_z
)
```

#### Point Constraint

When a point overlaps, constrained versions are created:

- **X-constraint**: If `point.min_x < placement.min_x`, create point with `max_x = placement.min_x - 1`
- **Y-constraint**: If `point.min_y < placement.min_y`, create point with `max_y = placement.min_y - 1`
- **Z-constraint**: If `point.min_z < placement.min_z`, create point with `max_z = placement.min_z - 1`

#### Eclipsing (Point Dominance)

A point `P1` eclipses `P2` if `P1` completely contains `P2`:
```
P1.min_x ≤ P2.min_x AND
P2.max_x ≤ P1.max_x AND
P1.min_y ≤ P2.min_y AND
P2.max_y ≤ P1.max_y AND
P1.min_z ≤ P2.min_z AND
P2.max_z ≤ P1.max_z
```

Eclipsed points are removed to reduce redundant candidates.

### Box Fitting Mathematics

#### 3D Fit Check

A box with dimensions `(box_dx, box_dy, box_dz)` fits in a point if:
```
box_dx ≤ point.dx AND
box_dy ≤ point.dy AND
box_dz ≤ point.dz
```

#### Container Fit Check

A box fits in a container with load dimensions `(load_dx, load_dy, load_dz)` if:
```
box_dx ≤ load_dx AND
box_dy ≤ load_dy AND
box_dz ≤ load_dz
```

#### Volume Constraint

```
box.volume ≤ container.max_load_volume
Where: max_load_volume = load_dx × load_dy × load_dz
```

#### Weight Constraint

```
box.weight ≤ container.max_load_weight
Total weight = container.empty_weight + sum(all_placed_boxes.weight)
Total weight ≤ container.empty_weight + container.max_load_weight
```

### Placement Mathematics

#### Placement Coordinates

A `Placement` represents a box at a specific point:

**Absolute coordinates:**
```
absolute_x = point.min_x
absolute_y = point.min_y
absolute_z = point.min_z
```

**End coordinates:**
```
absolute_end_x = point.min_x + box_dx - 1
absolute_end_y = point.min_y + box_dy - 1
absolute_end_z = point.min_z + box_dz - 1
```

#### Placement Intersection (Overlap Detection)

Two placements intersect if they overlap in all three dimensions:

**X-axis overlap:**
```
NOT (placement1_end_x < placement2.min_x OR 
     placement2_end_x < placement1.min_x)
```

**Y-axis overlap:**
```
NOT (placement1_end_y < placement2.min_y OR 
     placement2_end_y < placement1.min_y)
```

**Z-axis overlap:**
```
NOT (placement1_end_z < placement2.min_z OR 
     placement2_end_z < placement1.min_z)
```

**3D intersection:**
```
placement1 intersects placement2 IF:
    X_overlaps AND Y_overlaps AND Z_overlaps
```

### Key Formulas Summary

**Volume Calculations:**
```
Point Volume = dx × dy × dz
Box Volume = box_dx × box_dy × box_dz
Container Volume = dx × dy × dz
Load Volume = load_dx × load_dy × load_dz
```

**Area Calculations:**
```
Point Area (XY plane) = dx × dy
Box Area (base) = box_dx × box_dy
Container Maximum Area = load_dx × load_dy
```

**Weight Calculations:**
```
Container Total Weight = empty_weight + sum(placed_boxes.weight)
Remaining Weight = max_load_weight - sum(placed_boxes.weight)
```

---

## Codebase Structure

```
python-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application, endpoints
│   ├── schemas.py              # Pydantic request/response models
│   ├── visualization.py        # 3D PNG visualization generation
│   │
│   ├── models/                 # Core domain models
│   │   ├── box.py             # Box with rotations
│   │   ├── box_item.py        # Box with quantity
│   │   ├── box_item_group.py  # Grouped boxes
│   │   ├── box_stack_value.py # Box orientation/rotation
│   │   ├── container.py       # Container with constraints
│   │   ├── container_item.py  # Container with quantity
│   │   ├── dimension.py       # Dimension enum (X, Y, Z)
│   │   ├── order.py           # Order enum
│   │   ├── packager_result.py # Packing result wrapper
│   │   ├── placement.py       # Box placement in container
│   │   ├── point.py           # Free space point (base)
│   │   ├── rotation.py        # Rotation configuration
│   │   ├── stack.py           # Collection of placements
│   │   └── surface.py         # Surface enum
│   │
│   ├── packager/               # Packing algorithms
│   │   ├── base_packager.py   # Abstract base class
│   │   ├── laff_packager.py   # LAFF algorithm
│   │   ├── plain_packager.py  # Plain algorithm
│   │   └── brute_force_packager.py  # Brute force algorithm
│   │
│   ├── points/                 # Point calculation
│   │   ├── point_calculator_3d.py  # Extreme points algorithm
│   │   ├── simple_point_3d.py      # Simple point implementation
│   │   └── default_point_3d.py     # Default point with plane support
│   │
│   ├── iterator/               # Iteration utilities
│   │   └── permutation_rotation_iterator.py  # Permutation/rotation iterator
│   │
│   ├── comparator/             # Comparison utilities
│   └── utils/                  # Utility functions
│
├── packvenv/                   # Virtual environment (created during setup)
├── requirements.txt            # Python dependencies
├── run.py                      # Server startup script
└── README.md                   # This file
```

### Key Components

#### Models

- **Box**: Represents a 3D box with dimensions, weight, and allowed rotations
- **Container**: Represents a 3D container with load dimensions and weight limits
- **Placement**: Represents a box placed at a specific point in a container
- **Point**: Represents available free space in 3D
- **Stack**: Collection of placements in a container

#### Packagers

All packagers inherit from `Packager` base class and implement:
- `pack()`: Main packing method
- Container and box validation
- Deadline checking
- Result generation

#### Point Calculator

`PointCalculator3D` manages:
- Available free space points
- Point generation after placements
- Overlap detection and point constraint
- Eclipsing (removing redundant points)

---

## Workflow

### Complete Request Flow

```
1. Client sends POST /pack request
   ↓
2. FastAPI receives request
   ↓
3. Pydantic validates request schema
   ↓
4. Convert schemas to internal models:
   - BoxSchema → Box
   - ContainerSchema → Container
   - Build Rotation objects
   ↓
5. Select packager algorithm:
   - Check request.packagers
   - Default: LAFF
   ↓
6. Packager.pack() is called:
   - Filter boxes that fit in containers
   - Try each container type
   - Use PointCalculator3D for free space
   - Place boxes using algorithm logic
   - Validate weight/volume constraints
   - Check deadline periodically
   ↓
7. Convert results to schemas:
   - Container → PackedContainerSchema
   - Placements → PackedBoxSchema
   - Extract absolute coordinates
   ↓
8. Return PackResponse with results
```

### Packing Algorithm Flow (LAFF Example)

```
1. Sort boxes by area (largest first)
   ↓
2. For each container type:
   ↓
3. Initialize PointCalculator3D with container dimensions
   ↓
4. While boxes remain:
   ↓
5. Select box with largest area that fits
   ↓
6. Create new level (if needed):
   - Level height = box height
   - Place at (0, 0, level_offset)
   ↓
7. Fill level horizontally:
   - Find position that doesn't overlap
   - Place box
   - Update occupied regions
   ↓
8. Update PointCalculator3D:
   - Add placement
   - Generate new extreme points
   - Remove eclipsed points
   ↓
9. Check constraints:
   - Weight limit
   - Volume limit
   - Deadline
   ↓
10. Return best result
```

### Visualization Flow

```
1. Client sends POST /visualize with PackResponse
   ↓
2. Extract container dimensions from response
   ↓
3. For each container:
   - Draw container wireframe
   - Calculate box positions
   ↓
4. For each box:
   - Create 3D vertices
   - Generate faces
   - Apply color from palette
   - Add label
   ↓
5. Render with matplotlib/seaborn
   ↓
6. Export as PNG (200 DPI)
   ↓
7. Return PNG bytes
```

---

## Examples

### Example 1: Basic Packing

**Request:**
```json
{
  "containerItems": [{
    "container": {
      "id": "container-1",
      "dx": 10,
      "dy": 10,
      "dz": 10,
      "maxLoadWeight": 100,
      "emptyWeight": 1
    },
    "count": 1
  }],
  "boxItems": [
    {
      "box": {
        "id": "Shoes",
        "dx": 6,
        "dy": 10,
        "dz": 2,
        "weight": 25
      },
      "count": 1
    },
    {
      "box": {
        "id": "Hat",
        "dx": 4,
        "dy": 10,
        "dz": 2,
        "weight": 25
      },
      "count": 1
    },
    {
      "box": {
        "id": "Pants",
        "dx": 4,
        "dy": 10,
        "dz": 1,
        "weight": 50
      },
      "count": 1
    }
  ]
}
```

**Response:**
```json
{
  "status": 200,
  "message": "Packing successful",
  "duration": 1,
  "results": [{
    "container": {
      "id": "container-1",
      "weight": 101,
      "dx": 10,
      "dy": 10,
      "dz": 10
    },
    "boxes": [
      {
        "id": "Shoes",
        "x": 0,
        "y": 0,
        "z": 0,
        "dx": 6,
        "dy": 10,
        "dz": 2,
        "surface": "bottom"
      },
      {
        "id": "Hat",
        "x": 6,
        "y": 0,
        "z": 0,
        "dx": 4,
        "dy": 10,
        "dz": 2,
        "surface": "bottom"
      },
      {
        "id": "Pants",
        "x": 0,
        "y": 0,
        "z": 2,
        "dx": 4,
        "dy": 10,
        "dz": 1,
        "surface": "bottom"
      }
    ]
  }]
}
```

### Example 2: Using Plain Packager

```json
{
  "containerItems": [{
    "container": {
      "dx": 20,
      "dy": 20,
      "dz": 20,
      "maxLoadWeight": 500,
      "emptyWeight": 10
    },
    "count": 2
  }],
  "boxItems": [
    {
      "box": {
        "dx": 5,
        "dy": 5,
        "dz": 5,
        "weight": 10
      },
      "count": 10
    }
  ],
  "packagers": [{
    "id": "plain"
  }]
}
```

### Example 3: With Rotation Constraints

```json
{
  "containerItems": [{
    "container": {
      "dx": 10,
      "dy": 10,
      "dz": 10,
      "maxLoadWeight": 100,
      "emptyWeight": 1
    },
    "count": 1
  }],
  "boxItems": [{
    "box": {
      "dx": 8,
      "dy": 4,
      "dz": 2,
      "weight": 20,
      "surfaces": ["bottom"]  // Only allow bottom placement
    },
    "count": 1
  }]
}
```

### Example 4: Multiple Containers

```json
{
  "containerItems": [
    {
      "container": {
        "id": "small",
        "dx": 5,
        "dy": 5,
        "dz": 5,
        "maxLoadWeight": 50,
        "emptyWeight": 1
      },
      "count": 3
    },
    {
      "container": {
        "id": "large",
        "dx": 10,
        "dy": 10,
        "dz": 10,
        "maxLoadWeight": 200,
        "emptyWeight": 5
      },
      "count": 2
    }
  ],
  "boxItems": [{
    "box": {
      "dx": 4,
      "dy": 4,
      "dz": 4,
      "weight": 10
    },
    "count": 20
  }],
  "maxContainers": 5
}
```

---

## Visualization

### Generating Visualizations

The `/visualize` endpoint generates high-quality 3D PNG visualizations of packing results.

**Features:**
- Container wireframe visualization
- Color-coded boxes with labels
- Seaborn styling for professional appearance
- 200 DPI resolution
- Support for multiple containers

**Example:**
```bash
# First, get a packing result
curl -X POST "http://localhost:8000/pack" \
  -H "Content-Type: application/json" \
  -d @request.json > response.json

# Then generate visualization
curl -X POST "http://localhost:8000/visualize" \
  -H "Content-Type: application/json" \
  -d @response.json \
  --output visualization.png
```

**Visualization Details:**
- Each box is colored differently using Seaborn's "husl" palette
- Box IDs are displayed as labels
- Container dimensions are shown as wireframe
- Multiple containers are displayed side-by-side

---

## Performance Considerations

### Algorithm Selection Guide

| Algorithm | Best For | Max Boxes | Time Complexity | Space Utilization |
|-----------|----------|-----------|-----------------|-------------------|
| **LAFF** | General use | Unlimited | O(n² × m) | Good (85-95%) |
| **Plain** | Fast packing | Unlimited | O(n² × m) | Fair (75-85%) |
| **Brute Force** | Optimal solution | ≤10 | O(n! × r^n × m) | Excellent (90-98%) |

### Optimization Tips

1. **Use LAFF for most scenarios** - Best balance of speed and quality
2. **Use Plain for speed-critical applications** - Fastest algorithm
3. **Use Brute Force only for small problems** - Optimal but slow
4. **Set appropriate deadlines** - Prevents hanging on complex problems
5. **Limit maxContainers** - Reduces search space
6. **Filter boxes before sending** - Remove boxes that definitely won't fit

### Constraints Impact

- **Weight constraints**: Add O(n) validation per placement
- **Volume constraints**: Add O(n) validation per placement
- **Rotation constraints**: Multiply search space by number of rotations
- **Surface constraints**: Reduce available placements

### Scalability

- **Small problems** (< 20 boxes): All algorithms work well
- **Medium problems** (20-100 boxes): LAFF or Plain recommended
- **Large problems** (> 100 boxes): LAFF recommended, consider deadline
- **Very large problems** (> 1000 boxes): May need custom optimization

---

## Error Handling

### Common Errors

**400 Bad Request:**
- Missing `containerItems` or `boxItems`
- Invalid schema (missing required fields)
- Invalid dimensions (negative or zero)

**500 Internal Server Error:**
- Packing failed (no valid arrangement found)
- Timeout (exceeded deadline or maxDuration)
- Algorithm exception

### Error Response Format

```json
{
  "status": 500,
  "message": "Could not pack all items",
  "duration": 150,
  "results": []
}
```

---





