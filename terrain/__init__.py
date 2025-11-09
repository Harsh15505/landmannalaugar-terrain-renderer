"""
Terrain generation module
Handles heightmap generation, mesh creation, and texturing
"""

from .generator import TerrainGenerator
from .mesh import TerrainMesh

__all__ = ['TerrainGenerator', 'TerrainMesh']
