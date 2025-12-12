#!/usr/bin/env python3
"""
Script to run the 3D Bin Container Packing API server.

Note: Make sure to activate the virtual environment before running:
    source packvenv/bin/activate
    python run.py

Or install dependencies in your current environment:
    pip install -r requirements.txt
"""
import uvicorn  # type: ignore

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

