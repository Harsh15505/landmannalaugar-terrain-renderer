"""
Satellite imagery texture loader for terrain
Downloads and processes real satellite imagery from various sources
"""

import os
import sys
import numpy as np
from PIL import Image
import requests

# Add parent directory to path for config import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class SatelliteTexture:
    """Manages satellite texture loading and processing"""
    
    def __init__(self, lat: float, lon: float, radius_km: float = 10):
        """
        Initialize satellite texture loader
        
        Args:
            lat: Center latitude
            lon: Center longitude
            radius_km: Radius to cover (in kilometers)
        """
        self.lat = lat
        self.lon = lon
        self.radius_km = radius_km
        self.texture_path = "assets/textures/satellite_texture.png"
        self.texture_data = None
        self.width = 0
        self.height = 0
        
        print(f"\n{'='*60}")
        print("Satellite Texture System")
        print(f"{'='*60}")
        print(f"Location: {lat}°N, {lon}°W")
        print(f"Coverage: {radius_km}km radius")
        
    def load_or_download(self):
        """
        Load cached texture or download new one
        Returns True if texture is available
        """
        # Check for cached texture
        if os.path.exists(self.texture_path):
            print(f"\n✓ Found cached satellite texture: {self.texture_path}")
            return self._load_from_file(self.texture_path)
        
        print(f"\n⚠ No cached satellite texture found")
        print(f"\nTo use real satellite imagery:")
        print(f"1. Download satellite image for Landmannalaugar, Iceland")
        print(f"   Coordinates: {self.lat}°N, {self.lon}°W")
        print(f"   Coverage: {self.radius_km}km radius")
        print(f"\nOptions:")
        print(f"  A) Sentinel-2 (10m resolution):")
        print(f"     - Register at: https://dataspace.copernicus.eu/")
        print(f"     - Search for: {self.lat}, {self.lon}")
        print(f"     - Download True Color image (bands 4,3,2)")
        print(f"  B) Google Earth:")
        print(f"     - Open Google Earth Pro")
        print(f"     - Navigate to: {self.lat}, {self.lon}")
        print(f"     - Save satellite view as image")
        print(f"  C) USGS EarthExplorer:")
        print(f"     - Visit: https://earthexplorer.usgs.gov/")
        print(f"     - Search Landsat 8/9 imagery")
        print(f"\nSave downloaded image as:")
        print(f"  {os.path.abspath(self.texture_path)}")
        print(f"\n→ Falling back to procedural textures for now")
        
        return False
    
    def _load_from_file(self, filepath: str) -> bool:
        """Load texture from image file"""
        try:
            # Load image
            img = Image.open(filepath)
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Store dimensions
            self.width, self.height = img.size
            
            # Convert to numpy array (normalized 0-1)
            self.texture_data = np.array(img, dtype=np.float32) / 255.0
            
            print(f"✓ Satellite texture loaded: {self.width}×{self.height} pixels")
            return True
            
        except Exception as e:
            print(f"✗ Error loading texture: {e}")
            return False
    
    def sample(self, u: float, v: float) -> tuple:
        """
        Sample color from texture at UV coordinates
        
        Args:
            u: Horizontal coordinate (0-1)
            v: Vertical coordinate (0-1)
            
        Returns:
            (r, g, b) color tuple
        """
        if self.texture_data is None:
            return None
        
        # Clamp UV to [0, 1]
        u = max(0.0, min(1.0, u))
        v = max(0.0, min(1.0, v))
        
        # Convert to pixel coordinates
        x = int(u * (self.width - 1))
        y = int((1.0 - v) * (self.height - 1))  # Flip V (images are top-down)
        
        # Sample and return color
        color = self.texture_data[y, x]
        return tuple(color)
    
    def get_texture_array(self) -> np.ndarray:
        """Get raw texture data array"""
        return self.texture_data
    
    def is_available(self) -> bool:
        """Check if texture is loaded"""
        return self.texture_data is not None


def download_from_google_static_maps(lat: float, lon: float, 
                                     zoom: int = 13, 
                                     size: tuple = (640, 640),
                                     api_key: str = None) -> bool:
    """
    Download satellite imagery from Google Static Maps API
    
    Args:
        lat: Latitude
        lon: Longitude
        zoom: Zoom level (1-20, higher = more detail)
        size: Image size in pixels (max 640x640 for free tier)
        api_key: Google Maps API key (optional for limited use)
        
    Returns:
        True if download succeeded
    """
    # Ensure textures directory exists
    os.makedirs("assets/textures", exist_ok=True)
    
    # Build URL
    url = f"https://maps.googleapis.com/maps/api/staticmap"
    params = {
        'center': f"{lat},{lon}",
        'zoom': zoom,
        'size': f"{size[0]}x{size[1]}",
        'maptype': 'satellite',
        'format': 'png'
    }
    
    if api_key:
        params['key'] = api_key
    
    try:
        print(f"\n⬇ Attempting to download from Google Static Maps...")
        print(f"  URL: {url}")
        print(f"  Params: {params}")
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            # Save image
            output_path = "assets/textures/satellite_texture.png"
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            print(f"✓ Satellite image downloaded!")
            print(f"  Saved to: {output_path}")
            return True
        else:
            print(f"✗ Download failed: HTTP {response.status_code}")
            if 'error' in response.text:
                print(f"  Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Download error: {e}")
        return False


if __name__ == "__main__":
    # Test the satellite texture loader
    import sys
    sys.path.insert(0, '..')
    import config
    
    print("Testing Satellite Texture Loader")
    print("=" * 60)
    
    lat, lon = config.LATITUDE, config.LONGITUDE
    
    print(f"\nChecking for satellite texture at: {lat}°N, {lon}°W")
    
    # Test loading
    tex = SatelliteTexture(lat, lon)
    if tex.load_or_download():
        print("\n✓ Satellite texture system working!")
        
        # Test sampling
        color = tex.sample(0.5, 0.5)
        print(f"  Center pixel color: RGB{color}")
    else:
        print("\n⚠ No satellite texture available yet")
        print("  Follow the instructions in SATELLITE_TEXTURE_GUIDE.md")
