"""
Terrain heightmap generation using real DEM data or Perlin/Simplex noise
Creates realistic mountain-like elevation data
"""

import numpy as np
from opensimplex import OpenSimplex
import config
from .dem_loader_simple import DEMLoader  # Simplified DEM loader


class TerrainGenerator:
    """Generates procedural terrain heightmaps using noise OR loads real DEM data"""
    
    def __init__(self, seed: int = None, use_real_dem: bool = True):
        """
        Initialize terrain generator
        
        Args:
            seed: Random seed for consistent generation
            use_real_dem: Whether to use real DEM data (True) or procedural (False)
        """
        self.seed = seed or config.NOISE_SEED
        self.noise = OpenSimplex(seed=self.seed)
        self.use_real_dem = use_real_dem
        
        self.size = config.TERRAIN_SIZE
        self.scale = config.TERRAIN_SCALE
        self.height_scale = config.HEIGHT_SCALE
        
        # Noise parameters
        self.noise_scale = config.NOISE_SCALE
        self.octaves = config.NOISE_OCTAVES
        self.persistence = config.NOISE_PERSISTENCE
        self.lacunarity = config.NOISE_LACUNARITY
        
        print(f"Terrain Generator initialized:")
        print(f"  Mode: {'Real DEM Data' if use_real_dem else 'Procedural Noise'}")
        print(f"  Grid: {self.size}x{self.size}")
        print(f"  World size: {self.scale}x{self.scale} units")
        if not use_real_dem:
            print(f"  Max height: {self.height_scale} units")
            print(f"  Noise octaves: {self.octaves}")
    
    def generate_from_dem(self, lat: float, lon: float, size_km: float = 10.0) -> tuple:
        """
        Generate heightmap from real DEM data
        
        Args:
            lat: Center latitude
            lon: Center longitude
            size_km: Area radius in kilometers
        
        Returns:
            Tuple of (heightmap, metadata)
        """
        print(f"\n{'='*60}")
        print(f"Loading Real Terrain Data")
        print(f"{'='*60}")
        
        loader = DEMLoader(lat, lon, size_km)
        heightmap, metadata = loader.load_heightmap(target_size=self.size)
        
        if heightmap is None:
            print("⚠ Failed to load DEM, falling back to procedural...")
            return self.generate_heightmap_procedural(), {}
        
        # Heightmap is already normalized 0-1, just scale to world units
        heightmap_scaled = heightmap * self.height_scale
        
        print(f"\n✓ Real terrain heightmap ready")
        print(f"  Scaled range: 0 to {self.height_scale} units")
        
        return heightmap_scaled, metadata
    
    def generate_heightmap(self, lat: float = None, lon: float = None) -> tuple:
        """
        Generate heightmap (real DEM or procedural)
        
        Args:
            lat: Latitude (required for real DEM)
            lon: Longitude (required for real DEM)
        
        Returns:
            Tuple of (heightmap array, metadata dict)
        """
        if self.use_real_dem and lat is not None and lon is not None:
            return self.generate_from_dem(lat, lon)
        else:
            return self.generate_heightmap_procedural(), {}
    
    def generate_heightmap_procedural(self) -> np.ndarray:
        """
        Generate 2D heightmap using fractal noise
        
        Returns:
            2D numpy array of heights [0, height_scale]
        """
        print(f"Generating {self.size}x{self.size} heightmap...")
        
        heightmap = np.zeros((self.size, self.size), dtype=np.float32)
        
        # Multi-octave noise (fractal Brownian motion)
        max_amplitude = 0.0
        amplitude = 1.0
        frequency = 1.0
        
        for octave in range(self.octaves):
            for z in range(self.size):
                for x in range(self.size):
                    # Sample noise at different frequencies
                    sample_x = x * self.noise_scale * frequency
                    sample_z = z * self.noise_scale * frequency
                    
                    # Get noise value [-1, 1]
                    noise_value = self.noise.noise2(sample_x, sample_z)
                    
                    # Accumulate with current amplitude
                    heightmap[z, x] += noise_value * amplitude
            
            max_amplitude += amplitude
            amplitude *= self.persistence
            frequency *= self.lacunarity
        
        # Normalize to [0, 1]
        heightmap = (heightmap + max_amplitude) / (2.0 * max_amplitude)
        
        # Apply power curve for more dramatic peaks
        heightmap = np.power(heightmap, 1.3)
        
        # Scale to desired height
        heightmap *= self.height_scale
        
        print(f"✓ Heightmap generated")
        print(f"  Min height: {heightmap.min():.2f}")
        print(f"  Max height: {heightmap.max():.2f}")
        print(f"  Mean height: {heightmap.mean():.2f}")
        
        return heightmap
    
    def get_height_at(self, x: float, z: float, heightmap: np.ndarray) -> float:
        """
        Get interpolated height at world position
        
        Args:
            x: World X coordinate
            z: World Z coordinate
            heightmap: The heightmap array
        
        Returns:
            Interpolated height value
        """
        # Convert world coords to grid coords
        grid_x = (x + self.scale / 2) / self.scale * (self.size - 1)
        grid_z = (z + self.scale / 2) / self.scale * (self.size - 1)
        
        # Clamp to grid bounds
        grid_x = np.clip(grid_x, 0, self.size - 1)
        grid_z = np.clip(grid_z, 0, self.size - 1)
        
        # Bilinear interpolation
        x0 = int(grid_x)
        z0 = int(grid_z)
        x1 = min(x0 + 1, self.size - 1)
        z1 = min(z0 + 1, self.size - 1)
        
        fx = grid_x - x0
        fz = grid_z - z0
        
        h00 = heightmap[z0, x0]
        h10 = heightmap[z0, x1]
        h01 = heightmap[z1, x0]
        h11 = heightmap[z1, x1]
        
        h0 = h00 * (1 - fx) + h10 * fx
        h1 = h01 * (1 - fx) + h11 * fx
        
        return h0 * (1 - fz) + h1 * fz
