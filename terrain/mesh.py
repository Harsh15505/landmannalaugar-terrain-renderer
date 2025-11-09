"""
Terrain mesh generation from heightmap
Converts 2D height data into 3D triangulated mesh
"""

import numpy as np
from OpenGL.GL import *
import ctypes
import config
from terrain.satellite_texture import SatelliteTexture


class TerrainMesh:
    """Converts heightmap to renderable 3D mesh"""
    
    def __init__(self, heightmap: np.ndarray, metadata: dict = None, use_satellite: bool = True):
        """
        Initialize mesh from heightmap
        
        Args:
            heightmap: 2D array of height values
            metadata: Optional terrain metadata (water/lava masks, etc.)
            use_satellite: Try to use satellite texture if available
        """
        self.heightmap = heightmap
        self.metadata = metadata or {}
        self.size = heightmap.shape[0]
        self.scale = config.TERRAIN_SCALE
        
        # Extract masks if available
        self.water_mask = metadata.get('water_mask', None)
        self.geothermal_mask = metadata.get('geothermal_mask', None)
        # Note: No lava_mask - Landmannalaugar has no active lava
        
        # Satellite texture system
        self.satellite_texture = None
        self.use_satellite = use_satellite
        
        if use_satellite:
            self.satellite_texture = SatelliteTexture(
                config.LATITUDE, 
                config.LONGITUDE, 
                radius_km=10
            )
            self.satellite_texture.load_or_download()
        
        self.vertices = None
        self.indices = None
        self.vertex_count = 0
        self.index_count = 0
        
        # OpenGL buffers
        self.vao = None
        self.vbo = None
        self.ebo = None
        
        print(f"\nGenerating terrain mesh...")
        if self.satellite_texture and self.satellite_texture.is_available():
            print("  Using REAL satellite texture colors! 🛰️")
        else:
            print("  Using procedural texture colors")
        
        self._generate_mesh()
        self._calculate_normals()
        self._setup_gl_buffers()
    
    def _calculate_slope(self, x, z):
        """Calculate terrain slope at given position"""
        # Use finite differences to estimate slope
        if x <= 0 or x >= self.size - 1 or z <= 0 or z >= self.size - 1:
            return 0.0
        
        # Sample neighboring heights
        h_left = self.heightmap[z, x - 1]
        h_right = self.heightmap[z, x + 1]
        h_up = self.heightmap[z - 1, x]
        h_down = self.heightmap[z + 1, x]
        
        # Calculate gradients
        dx = (h_right - h_left) / 2.0
        dz = (h_down - h_up) / 2.0
        
        # Slope magnitude (0 = flat, higher = steeper)
        slope = np.sqrt(dx * dx + dz * dz)
        return slope
    
    def _get_terrain_color(self, x, z, world_y, height_ratio):
        """
        Calculate color based on height, slope, and moisture
        Matches Landmannalaugar's distinctive rhyolite colors from the reference image
        """
        # Check for geological features first
        is_water = self.water_mask is not None and self.water_mask[z, x] > 0.2
        is_geothermal = self.geothermal_mask is not None and self.geothermal_mask[z, x] > 0.3
        
        if is_geothermal:
            # Geothermal hot springs - milky blue-white (silica deposits)
            thermal_intensity = self.geothermal_mask[z, x]
            return [0.85 * thermal_intensity, 0.9 * thermal_intensity, 0.95]
        
        if is_water:
            # Glacial water - deep blue-green
            water_depth = self.water_mask[z, x]
            return [0.2, 0.45 + water_depth * 0.15, 0.65 + water_depth * 0.2]
        
        # Calculate slope for texture variation
        slope = self._calculate_slope(x, z)
        
        # Add subtle noise for texture variation (like real mineral deposits)
        noise = (np.sin(x * 0.1 + z * 0.13) * 0.5 + 0.5) * 0.15
        
        # Define base colors matching the Landmannalaugar image
        # Valley floors - dark volcanic sand, some greenish moss
        valley_color = np.array([0.22, 0.25, 0.20])
        
        # Lower slopes - SIGNATURE rust-red/orange rhyolite (iron oxidation)
        # This is the dominant color in the photo!
        rust_color = np.array([0.65, 0.35, 0.25])  # Deep rust/terracotta
        orange_color = np.array([0.75, 0.45, 0.30])  # Brighter orange patches
        
        # Mid slopes - Yellow-green sulfur and weathered rhyolite
        yellow_color = np.array([0.70, 0.65, 0.35])  # Golden yellow
        green_color = np.array([0.55, 0.60, 0.40])  # Mossy green
        
        # Upper slopes - Pale weathered rhyolite and gray volcanic rock
        pale_color = np.array([0.65, 0.60, 0.55])  # Tan/beige
        gray_color = np.array([0.55, 0.55, 0.50])  # Blue-gray stone
        
        # Peaks - Light gray with hints of green (lichen/moss)
        peak_color = np.array([0.70, 0.75, 0.70])
        
        # Blend colors based on height with smooth transitions
        if height_ratio < 0.15:
            # Deep valleys
            color = valley_color
        elif height_ratio < 0.35:
            # Lower slopes - transition from valley to rust
            t = (height_ratio - 0.15) / 0.20
            color = valley_color * (1 - t) + rust_color * t
        elif height_ratio < 0.50:
            # Main rust-red zone (THE signature Landmannalaugar color!)
            # Add variation between rust and orange
            t = (height_ratio - 0.35) / 0.15
            base = rust_color * (1 - t) + orange_color * t
            # Steeper slopes show more exposed rock (deeper rust)
            if slope > 0.3:
                color = base * 0.9  # Darker on steep slopes
            else:
                color = base
        elif height_ratio < 0.65:
            # Mid slopes - yellow and green zones
            t = (height_ratio - 0.50) / 0.15
            # Mix yellow and green based on position
            if (x + z) % 20 < 10:  # Striated pattern like real minerals
                color = orange_color * (1 - t) + yellow_color * t
            else:
                color = yellow_color * (1 - t) + green_color * t
        elif height_ratio < 0.80:
            # Upper slopes - pale weathered rhyolite
            t = (height_ratio - 0.65) / 0.15
            color = pale_color * (1 - t) + gray_color * t
        else:
            # Peaks - light gray with moss
            t = (height_ratio - 0.80) / 0.20
            color = gray_color * (1 - t) + peak_color * t
        
        # Add slope-based darkening (shadows in crevices)
        if slope > 0.5:
            color *= (1.0 - (slope - 0.5) * 0.3)
        
        # Add noise variation (mineral patches)
        color += noise * 0.1
        
        # Clamp to valid range
        color = np.clip(color, 0.0, 1.0)
        
        return color.tolist()
    
    def _generate_mesh(self):
        """Generate vertices and indices from heightmap"""
        # Calculate world space dimensions
        step = self.scale / (self.size - 1)
        
        # Create vertex array: position (3) + normal (3) + color (3)
        vertices_list = []
        
        # Check if satellite texture is available
        use_satellite = self.satellite_texture and self.satellite_texture.is_available()
        
        for z in range(self.size):
            for x in range(self.size):
                # World position (centered at origin)
                world_x = x * step - self.scale / 2
                world_z = z * step - self.scale / 2
                world_y = self.heightmap[z, x]
                
                # Calculate height ratio for fallback procedural colors
                height_ratio = world_y / config.HEIGHT_SCALE
                
                # Calculate UV coordinates (0 to 1 across terrain)
                u = x / (self.size - 1)
                v = z / (self.size - 1)
                
                # Get color from satellite texture or procedural generation
                if use_satellite:
                    # Use REAL satellite imagery colors! 🛰️
                    color = self.satellite_texture.sample(u, v)
                else:
                    # Fall back to procedural texturing
                    color = self._get_terrain_color(x, z, world_y, height_ratio)
                
                # Add vertex: pos + normal (placeholder) + color
                vertices_list.extend([
                    world_x, world_y, world_z,  # Position
                    0.0, 1.0, 0.0,               # Normal (will calculate later)
                    color[0], color[1], color[2] # Color (satellite or procedural)
                ])
        
        self.vertices = np.array(vertices_list, dtype=np.float32)
        self.vertex_count = len(vertices_list) // 9
        
        # Generate indices for triangles
        indices_list = []
        
        for z in range(self.size - 1):
            for x in range(self.size - 1):
                # Two triangles per quad
                top_left = z * self.size + x
                top_right = top_left + 1
                bottom_left = (z + 1) * self.size + x
                bottom_right = bottom_left + 1
                
                # First triangle (counter-clockwise)
                indices_list.extend([top_left, bottom_left, top_right])
                
                # Second triangle
                indices_list.extend([top_right, bottom_left, bottom_right])
        
        self.indices = np.array(indices_list, dtype=np.uint32)
        self.index_count = len(indices_list)
        
        print(f"✓ Mesh generated: {self.vertex_count:,} vertices, {self.index_count // 3:,} triangles")
    
    def _calculate_normals(self):
        """Calculate smooth vertex normals for lighting"""
        # Extract positions from vertex array
        positions = self.vertices.reshape(-1, 9)[:, 0:3]
        normals = np.zeros_like(positions)
        
        # Accumulate face normals
        for i in range(0, self.index_count, 3):
            i0, i1, i2 = self.indices[i], self.indices[i+1], self.indices[i+2]
            
            v0 = positions[i0]
            v1 = positions[i1]
            v2 = positions[i2]
            
            # Calculate face normal
            edge1 = v1 - v0
            edge2 = v2 - v0
            face_normal = np.cross(edge1, edge2)
            
            # Accumulate to vertex normals
            normals[i0] += face_normal
            normals[i1] += face_normal
            normals[i2] += face_normal
        
        # Normalize all normals
        lengths = np.linalg.norm(normals, axis=1, keepdims=True)
        lengths[lengths == 0] = 1  # Avoid division by zero
        normals = normals / lengths
        
        # Update vertex array with calculated normals
        for i in range(self.vertex_count):
            self.vertices[i * 9 + 3] = normals[i, 0]
            self.vertices[i * 9 + 4] = normals[i, 1]
            self.vertices[i * 9 + 5] = normals[i, 2]
        
        print(f"✓ Normals calculated")
    
    def _setup_gl_buffers(self):
        """Create OpenGL buffers for rendering"""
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
        
        # Vertex attributes: position (0), normal (1), color (2)
        stride = 9 * 4  # 9 floats per vertex
        
        # Position attribute (location = 0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        # Normal attribute (location = 1)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(3 * 4))
        glEnableVertexAttribArray(1)
        
        # Color attribute (location = 2)
        glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(6 * 4))
        glEnableVertexAttribArray(2)
        
        glBindVertexArray(0)
        
        print(f"✓ OpenGL buffers created (VAO: {self.vao})")
    
    def render(self):
        """Render the terrain mesh"""
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.index_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])
        if self.ebo:
            glDeleteBuffers(1, [self.ebo])
