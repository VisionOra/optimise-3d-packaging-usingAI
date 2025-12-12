# 3D Bin Container Packing - Python FastAPI Implementation

This is a Python/FastAPI implementation of the 3D bin container packing library, providing the same functionality as the Java/Maven version.

## Features

- Short and predictable calculation time
- Fairly good use of container space
- Brute-force support for low number of boxes (ideal for small orders)
- Multiple packing algorithms:
  - **PlainPackager** - Simple packager selecting largest volume first
  - **LargestAreaFitFirstPackager (LAFF)** - Efficient algorithm based on area coverage
  - **BruteForcePackager** - Tries all permutations (best for ≤10 boxes)

## Installation

```bash
cd python-api
pip install -r requirements.txt
```

## Running the Server

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### POST /pack

Pack boxes into containers.

**Request Body:**
```json
{
  "containerItems": [
    {
      "container": {
        "id": "container-1",
        "dx": 100,
        "dy": 100,
        "dz": 100,
        "maxLoadWeight": 1000,
        "emptyWeight": 10
      },
      "count": 10
    }
  ],
  "boxItems": [
    {
      "box": {
        "id": "box-1",
        "dx": 20,
        "dy": 30,
        "dz": 15,
        "weight": 50
      },
      "count": 5
    }
  ],
  "maxContainers": 5,
  "maxDuration": 5000,
  "packagers": [
    {"id": "laff"}
  ]
}
```

**Response:**
```json
{
  "status": 200,
  "message": "Packing successful",
  "duration": 125,
  "results": [
    {
      "container": {
        "id": "container-1",
        "weight": 260
      },
      "boxes": [
        {
          "id": "box-1",
          "x": 0,
          "y": 0,
          "z": 0,
          "dx": 20,
          "dy": 30,
          "dz": 15,
          "surface": "bottom"
        }
      ]
    }
  ]
}
```

### Packager Options

- `plain` - Simple packager
- `laff` or `largestareafit` - Largest Area Fit First (default)
- `bruteforce` or `brute_force` - Brute force (for small orders)

### GET /health

Health check endpoint.

### GET /docs

OpenAPI documentation (Swagger UI).

## Usage Example

```python
import requests

response = requests.post('http://localhost:8000/pack', json={
    "containerItems": [{
        "container": {
            "id": "1",
            "dx": 10,
            "dy": 10,
            "dz": 3,
            "maxLoadWeight": 100,
            "emptyWeight": 1
        },
        "count": 10
    }],
    "boxItems": [
        {
            "box": {"id": "Shoes", "dx": 6, "dy": 10, "dz": 2, "weight": 25},
            "count": 1
        },
        {
            "box": {"id": "Pants", "dx": 4, "dy": 10, "dz": 1, "weight": 25},
            "count": 1
        },
        {
            "box": {"id": "Hat", "dx": 4, "dy": 10, "dz": 2, "weight": 50},
            "count": 1
        }
    ],
    "maxContainers": 1
})

print(response.json())
```

## Box Rotation

By default, boxes can be rotated in 2D (bottom surface down with 90° rotation).
To enable 3D rotation, specify surfaces in the box definition:

```json
{
  "box": {
    "id": "box-1",
    "dx": 20,
    "dy": 30,
    "dz": 15,
    "weight": 50,
    "surfaces": ["all"]
  }
}
```

Available surface options:
- `all` - All rotations allowed (3D)
- `bottom`, `top`, `left`, `right`, `front`, `rear` - Specific surfaces
- `bottomAtZeroDegrees`, `bottomAtNinetyDegrees`, etc. - Specific rotation angles



