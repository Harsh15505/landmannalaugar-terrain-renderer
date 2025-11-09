"""
Satellite imagery downloader for terrain texturing
Uses free satellite imagery APIs
"""

import os
import requests
import numpy as np
from PIL import Image
import config


class SatelliteImagery:
    """Downloads satellite imagery for terrain texturing"""
    
    def __init__(self, lat: float, lon: float, size_km: float = 10.0):
        """
        Initialize satellite imagery downloader
        
        Args:
            lat: Center latitude
            lon: Center longitude
            size_km: Area size in kilometers
        """
        self.lat = lat
        self.lon = lon
        self.size_km = size_km
        
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.texture_file = os.path.join(self.data_dir, 'satellite_texture.png')
    
    def download_sentinel2_preview(self, zoom: int = 12) -> bool:
        """
        Download Sentinel-2 preview using Sentinel Hub or similar service
        
        For now, we'll use a simpler approach with map tiles
        """
        print("\nDownloading satellite imagery...")
        print("  (Using map tile service)")
        
        try:
            # Calculate tile coordinates
            lat_rad = np.radians(self.lat)
            n = 2.0 ** zoom
            xtile = int((self.lon + 180.0) / 360.0 * n)
            ytile = int((1.0 - np.log(np.tan(lat_rad) + (1 / np.cos(lat_rad))) / np.pi) / 2.0 * n)
            
            # Download multiple tiles for better coverage
            tiles = []
            tile_size = 256
            grid_size = 2  # 2x2 grid
            
            for dy in range(-grid_size//2, grid_size//2 + 1):
                row = []
                for dx in range(-grid_size//2, grid_size//2 + 1):
                    x = xtile + dx
                    y = ytile + dy
                    
                    # Try OpenStreetMap satellite layer (Esri World Imagery)
                    url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{y}/{x}"
                    
                    try:
                        response = requests.get(url, timeout=10)
                        if response.status_code == 200:
                            img = Image.open(BytesIO(response.content))
                            row.append(np.array(img))
                        else:
                            # Fallback to black tile
                            row.append(np.zeros((tile_size, tile_size, 3), dtype=np.uint8))
                    except:
                        row.append(np.zeros((tile_size, tile_size, 3), dtype=np.uint8))
                
                if row:
                    tiles.append(np.hstack(row))
            
            if tiles:
                combined = np.vstack(tiles)
                img = Image.fromarray(combined)
                img.save(self.texture_file)
                print(f"✓ Satellite texture saved: {self.texture_file}")
                print(f"  Size: {combined.shape[1]}x{combined.shape[0]}")
                return True
            
        except Exception as e:
            print(f"⚠ Error downloading imagery: {e}")
        
        return False
    
    def generate_procedural_texture(self, size: int = 1024) -> bool:
        """
        Generate realistic procedural texture based on terrain type
        (Fallback if satellite download fails)
        """
        print("\nGenerating procedural terrain texture...")
        
        try:
            # Create base texture with volcanic colors
            texture = np.zeros((size, size, 3), dtype=np.uint8)
            
            # Add noise for variation
            from opensimplex import OpenSimplex
            noise = OpenSimplex(seed=42)
            
            for y in range(size):
                for x in range(size):
                    # Multi-scale noise
                    n = (
                        noise.noise2(x * 0.01, y * 0.01) * 0.5 +
                        noise.noise2(x * 0.05, y * 0.05) * 0.3 +
                        noise.noise2(x * 0.1, y * 0.1) * 0.2
                    )
                    
                    # Normalize to [0, 1]
                    n = (n + 1.0) / 2.0
                    
                    # Volcanic terrain colors (browns, greens, grays)
                    if n < 0.3:
                        # Dark volcanic rock
                        color = np.array([40, 35, 30]) + n * 30
                    elif n < 0.5:
                        # Brown earth
                        color = np.array([90, 70, 50]) + n * 40
                    elif n < 0.7:
                        # Moss/grass
                        color = np.array([80, 100, 60]) + n * 30
                    else:
                        # Light rock/sand
                        color = np.array([140, 130, 110]) + n * 30
                    
                    texture[y, x] = np.clip(color, 0, 255)
            
            # Save texture
            img = Image.fromarray(texture)
            img.save(self.texture_file)
            print(f"✓ Procedural texture generated: {self.texture_file}")
            return True
            
        except Exception as e:
            print(f"⚠ Error generating texture: {e}")
            return False
    
    def load_texture(self) -> np.ndarray:
        """
        Load texture from file
        
        Returns:
            Texture array or None
        """
        if not os.path.exists(self.texture_file):
            print("⚠ Texture not found, generating procedural...")
            if not self.generate_procedural_texture():
                return None
        
        try:
            img = Image.open(self.texture_file)
            texture = np.array(img)
            print(f"✓ Texture loaded: {texture.shape}")
            return texture
        except Exception as e:
            print(f"⚠ Error loading texture: {e}")
            return None
