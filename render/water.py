"""
Water plane rendering system
Renders water bodies with reflections and animated waves
"""

import numpy as np
from OpenGL.GL import *
import ctypes
import config


class WaterPlane:
    """Renders water plane with reflections and waves"""
    
    def __init__(self, water_mask: np.ndarray, heightmap: np.ndarray, water_level: float = 0.5):
        """
        Initialize water plane from water mask
        
        Args:
            water_mask: 2D array indicating water locations (0-1)
            heightmap: Terrain heightmap for water placement (normalized 0-1)
            water_level: Height multiplier for water plane (0-1, relative to terrain range)
        """
        self.water_mask = water_mask
        self.heightmap = heightmap
        self.size = water_mask.shape[0]
        self.scale = config.TERRAIN_SCALE
        
        # Heightmap is ALREADY scaled to world units, NOT normalized 0-1!
        min_h = np.min(heightmap)  # e.g., 39.346 units
        max_h = np.max(heightmap)   # e.g., 72.809 units
        # Place water between min and max terrain (e.g., 0.5 = halfway between valleys and peaks)
        self.water_level = min_h + (max_h - min_h) * water_level
        
        self.vertices = None
        self.indices = None
        self.vertex_count = 0
        self.index_count = 0
        
        # OpenGL buffers
        self.vao = None
        self.vbo = None
        self.ebo = None
        
        # Water properties
        self.wave_height = 0.5  # Wave amplitude
        self.water_alpha = 0.8  # Transparency (0=transparent, 1=opaque)
        
        print(f"\nGenerating water plane...")
        print(f"  Water level: {self.water_level:.2f} units")
        self._generate_water_plane()
        self._setup_gl_buffers()
    
    def _generate_water_plane(self):
        """Generate water plane vertices where water exists"""
        vertices_list = []
        indices_list = []
        vertex_map = {}  # Track vertex indices for shared vertices
        current_vertex = 0
        
        step = self.scale / (self.size - 1)
        
        # Generate water quads where water mask indicates water
        for z in range(self.size - 1):
            for x in range(self.size - 1):
                # Check if this quad has water (any corner > threshold)
                water_strength = (
                    self.water_mask[z, x] +
                    self.water_mask[z, x + 1] +
                    self.water_mask[z + 1, x] +
                    self.water_mask[z + 1, x + 1]
                ) / 4.0
                
                if water_strength > 0.2:  # Threshold for water presence
                    # Calculate water height - PLACE WATER AT FIXED LOW LEVEL
                    # This makes water clearly visible in valleys
                    water_height = self.water_level  # Use fixed water level instead of terrain-based
                    
                    # Create quad vertices
                    quad_corners = [
                        (x, z),
                        (x + 1, z),
                        (x + 1, z + 1),
                        (x, z + 1)
                    ]
                    
                    quad_indices = []
                    for gx, gz in quad_corners:
                        vertex_key = (gx, gz)
                        
                        if vertex_key not in vertex_map:
                            # World position
                            world_x = gx * step - self.scale / 2
                            world_z = gz * step - self.scale / 2
                            
                            # UV coordinates for texture/animation
                            u = gx / (self.size - 1)
                            v = gz / (self.size - 1)
                            
                            # Add vertex: position (3) + texcoord (2)
                            vertices_list.extend([
                                world_x, water_height, world_z,  # Position
                                u, v  # TexCoord
                            ])
                            
                            vertex_map[vertex_key] = current_vertex
                            quad_indices.append(current_vertex)
                            current_vertex += 1
                        else:
                            quad_indices.append(vertex_map[vertex_key])
                    
                    # Create two triangles for the quad
                    if len(quad_indices) == 4:
                        # Triangle 1
                        indices_list.extend([quad_indices[0], quad_indices[1], quad_indices[2]])
                        # Triangle 2
                        indices_list.extend([quad_indices[0], quad_indices[2], quad_indices[3]])
        
        if len(vertices_list) == 0:
            print("⚠ No water areas found in terrain")
            self.vertices = np.array([], dtype=np.float32)
            self.indices = np.array([], dtype=np.uint32)
            self.vertex_count = 0
            self.index_count = 0
            return
        
        self.vertices = np.array(vertices_list, dtype=np.float32)
        self.indices = np.array(indices_list, dtype=np.uint32)
        self.vertex_count = len(vertices_list) // 5  # 5 floats per vertex
        self.index_count = len(indices_list)
        
        print(f"✓ Water plane generated: {self.vertex_count:,} vertices, {self.index_count // 3:,} triangles")
    
    def _setup_gl_buffers(self):
        """Create OpenGL buffers for water rendering"""
        if self.vertex_count == 0:
            return
        
        # Create VAO, VBO, EBO
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)
        
        glBindVertexArray(self.vao)
        
        # Upload vertex data
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, self.vertices.nbytes, self.vertices, GL_STATIC_DRAW)
        
        # Upload index data
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)
        
        # Vertex attributes: position (0), texcoord (1)
        stride = 5 * 4  # 5 floats per vertex
        
        # Position attribute (location = 0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        # TexCoord attribute (location = 1)
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(3 * 4))
        glEnableVertexAttribArray(1)
        
        glBindVertexArray(0)
        
        print(f"✓ Water OpenGL buffers created (VAO: {self.vao})")
    
    def render(self):
        """Render the water plane"""
        if self.vertex_count == 0:
            return
        
        # Enable blending for transparency
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        # Render water
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.index_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
        
        glDisable(GL_BLEND)
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])
        if self.ebo:
            glDeleteBuffers(1, [self.ebo])
