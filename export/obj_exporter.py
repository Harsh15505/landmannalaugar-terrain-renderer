"""
OBJ and PLY mesh exporter for terrain
Exports terrain mesh with vertex colors from satellite texture
"""

import numpy as np
import os
from datetime import datetime


def export_terrain_obj(terrain_mesh, filepath: str = None, include_texture: bool = True):
    """
    Export terrain to Wavefront OBJ format
    
    Args:
        terrain_mesh: TerrainMesh object with vertices and colors
        filepath: Output file path (auto-generated if None)
        include_texture: Include vertex colors in export
    """
    if filepath is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"terrain_export_{timestamp}.obj"
    
    # Ensure .obj extension
    if not filepath.endswith('.obj'):
        filepath += '.obj'
    
    print(f"\n{'='*60}")
    print(f"📦 Exporting Terrain to OBJ")
    print(f"{'='*60}")
    print(f"File: {filepath}")
    print(f"Vertices: {terrain_mesh.vertex_count:,}")
    print(f"Triangles: {terrain_mesh.index_count // 3:,}")
    
    # Get vertex data
    vertices = terrain_mesh.vertices
    indices = terrain_mesh.indices
    
    # Reshape vertices (assumes format: [x, y, z, nx, ny, nz, r, g, b, ...])
    vertex_stride = len(vertices) // terrain_mesh.vertex_count
    vertices_reshaped = vertices.reshape(terrain_mesh.vertex_count, vertex_stride)
    
    with open(filepath, 'w') as f:
        # Write header
        f.write(f"# Terrain exported from Landmannalaugar terrain generator\n")
        f.write(f"# Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"# Vertices: {terrain_mesh.vertex_count}\n")
        f.write(f"# Faces: {terrain_mesh.index_count // 3}\n")
        f.write(f"#\n\n")
        
        # Write vertices (positions)
        print("  → Writing vertices...")
        for i in range(terrain_mesh.vertex_count):
            x, y, z = vertices_reshaped[i, 0:3]
            f.write(f"v {x:.6f} {y:.6f} {z:.6f}")
            
            # Add vertex colors if available (OBJ extension)
            if include_texture and vertex_stride >= 9:
                r, g, b = vertices_reshaped[i, 6:9]
                f.write(f" {r:.6f} {g:.6f} {b:.6f}")
            
            f.write("\n")
        
        # Write normals if available
        if vertex_stride >= 6:
            print("  → Writing normals...")
            for i in range(terrain_mesh.vertex_count):
                nx, ny, nz = vertices_reshaped[i, 3:6]
                f.write(f"vn {nx:.6f} {ny:.6f} {nz:.6f}\n")
        
        # Write faces
        print("  → Writing faces...")
        has_normals = vertex_stride >= 6
        for i in range(0, terrain_mesh.index_count, 3):
            # OBJ indices are 1-based
            v1 = indices[i] + 1
            v2 = indices[i + 1] + 1
            v3 = indices[i + 2] + 1
            
            if has_normals:
                f.write(f"f {v1}//{v1} {v2}//{v2} {v3}//{v3}\n")
            else:
                f.write(f"f {v1} {v2} {v3}\n")
    
    file_size = os.path.getsize(filepath) / (1024 * 1024)  # MB
    print(f"✓ Export complete!")
    print(f"  File size: {file_size:.2f} MB")
    print(f"  Location: {os.path.abspath(filepath)}")
    print(f"{'='*60}\n")
    
    return filepath


def export_terrain_ply(terrain_mesh, filepath: str = None):
    """
    Export terrain to PLY format (better for vertex colors)
    
    Args:
        terrain_mesh: TerrainMesh object with vertices and colors
        filepath: Output file path (auto-generated if None)
    """
    if filepath is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"terrain_export_{timestamp}.ply"
    
    # Ensure .ply extension
    if not filepath.endswith('.ply'):
        filepath += '.ply'
    
    print(f"\n{'='*60}")
    print(f"📦 Exporting Terrain to PLY")
    print(f"{'='*60}")
    print(f"File: {filepath}")
    print(f"Vertices: {terrain_mesh.vertex_count:,}")
    print(f"Triangles: {terrain_mesh.index_count // 3:,}")
    
    # Get vertex data
    vertices = terrain_mesh.vertices
    indices = terrain_mesh.indices
    
    # Reshape vertices
    vertex_stride = len(vertices) // terrain_mesh.vertex_count
    vertices_reshaped = vertices.reshape(terrain_mesh.vertex_count, vertex_stride)
    
    has_normals = vertex_stride >= 6
    has_colors = vertex_stride >= 9
    
    with open(filepath, 'w') as f:
        # Write PLY header
        f.write("ply\n")
        f.write("format ascii 1.0\n")
        f.write(f"comment Terrain exported from Landmannalaugar terrain generator\n")
        f.write(f"comment Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"element vertex {terrain_mesh.vertex_count}\n")
        f.write("property float x\n")
        f.write("property float y\n")
        f.write("property float z\n")
        
        if has_normals:
            f.write("property float nx\n")
            f.write("property float ny\n")
            f.write("property float nz\n")
        
        if has_colors:
            f.write("property uchar red\n")
            f.write("property uchar green\n")
            f.write("property uchar blue\n")
        
        f.write(f"element face {terrain_mesh.index_count // 3}\n")
        f.write("property list uchar int vertex_indices\n")
        f.write("end_header\n")
        
        # Write vertices
        print("  → Writing vertices...")
        for i in range(terrain_mesh.vertex_count):
            x, y, z = vertices_reshaped[i, 0:3]
            f.write(f"{x:.6f} {y:.6f} {z:.6f}")
            
            if has_normals:
                nx, ny, nz = vertices_reshaped[i, 3:6]
                f.write(f" {nx:.6f} {ny:.6f} {nz:.6f}")
            
            if has_colors:
                r, g, b = vertices_reshaped[i, 6:9]
                # Convert 0-1 float to 0-255 int
                r_int = int(r * 255)
                g_int = int(g * 255)
                b_int = int(b * 255)
                f.write(f" {r_int} {g_int} {b_int}")
            
            f.write("\n")
        
        # Write faces
        print("  → Writing faces...")
        for i in range(0, terrain_mesh.index_count, 3):
            v1 = indices[i]
            v2 = indices[i + 1]
            v3 = indices[i + 2]
            f.write(f"3 {v1} {v2} {v3}\n")
    
    file_size = os.path.getsize(filepath) / (1024 * 1024)  # MB
    print(f"✓ Export complete!")
    print(f"  File size: {file_size:.2f} MB")
    print(f"  Location: {os.path.abspath(filepath)}")
    print(f"  💡 Import into Blender, MeshLab, or CloudCompare")
    print(f"{'='*60}\n")
    
    return filepath
