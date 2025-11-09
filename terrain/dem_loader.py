"""
Real DEM (Digital Elevation Model) data loader
Downloads and processes actual terrain elevation data
"""

import os
import subprocess
import numpy as np
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
import config


class DEMLoader:
    """Downloads and loads real elevation data"""
    
    def __init__(self, lat: float, lon: float, size_km: float = 10.0):
        """
        Initialize DEM loader
        
        Args:
            lat: Center latitude
            lon: Center longitude  
            size_km: Area size in kilometers (radius)
        """
        self.lat = lat
        self.lon = lon
        self.size_km = size_km
        
        # Calculate bounding box (approximately)
        # 1 degree latitude ≈ 111 km
        # 1 degree longitude varies by latitude
        lat_offset = size_km / 111.0
        lon_offset = size_km / (111.0 * np.cos(np.radians(lat)))
        
        self.bbox = {
            'west': lon - lon_offset,
            'east': lon + lon_offset,
            'south': lat - lat_offset,
            'north': lat + lat_offset
        }
        
        # Create data directory
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.dem_file = os.path.join(self.data_dir, 'terrain_dem.tif')
        
        print(f"DEM Loader initialized:")
        print(f"  Center: {lat:.4f}°N, {lon:.4f}°W")
        print(f"  Radius: {size_km} km")
        print(f"  Bounding box:")
        print(f"    North: {self.bbox['north']:.4f}°")
        print(f"    South: {self.bbox['south']:.4f}°")
        print(f"    East: {self.bbox['east']:.4f}°")
        print(f"    West: {self.bbox['west']:.4f}°")
    
    def download_dem(self, product: str = 'SRTM3') -> bool:
        """
        Download DEM data using elevation library
        
        Args:
            product: DEM product ('SRTM1' for 30m, 'SRTM3' for 90m)
        
        Returns:
            True if successful
        """
        print(f"\nDownloading {product} DEM data...")
        print(f"  (This may take a moment for first-time download)")
        
        try:
            # Use elevation library to download SRTM data
            # Note: --product flag is not supported in some versions, removed
            cmd = [
                'eio',
                'clip',
                '-o', self.dem_file,
                '--bounds', 
                str(self.bbox['west']),
                str(self.bbox['south']),
                str(self.bbox['east']),
                str(self.bbox['north'])
            ]
            
            print(f"  Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✓ DEM data downloaded: {self.dem_file}")
                return True
            else:
                print(f"⚠ Download failed: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"⚠ Error downloading DEM: {e}")
            return False
    
    def load_heightmap(self, target_size: int = 512) -> tuple:
        """
        Load and resample DEM data to create heightmap
        
        Args:
            target_size: Target grid size (e.g., 512x512)
        
        Returns:
            Tuple of (heightmap array, metadata dict)
        """
        if not os.path.exists(self.dem_file):
            print("⚠ DEM file not found, downloading...")
            if not self.download_dem():
                print("⚠ Could not download DEM data!")
                return None, None
        
        print(f"\nLoading DEM from: {self.dem_file}")
        
        try:
            with rasterio.open(self.dem_file) as src:
                # Read elevation data
                elevation_data = src.read(1)
                
                # Get metadata
                metadata = {
                    'width': src.width,
                    'height': src.height,
                    'crs': src.crs,
                    'bounds': src.bounds,
                    'transform': src.transform,
                    'nodata': src.nodata
                }
                
                print(f"✓ DEM loaded:")
                print(f"  Original size: {src.width}x{src.height}")
                print(f"  Bounds: {src.bounds}")
                print(f"  CRS: {src.crs}")
                
                # Replace nodata values with interpolation
                if metadata['nodata'] is not None:
                    mask = elevation_data == metadata['nodata']
                    if mask.any():
                        print(f"  Filling {mask.sum()} nodata pixels...")
                        # Simple nearest neighbor fill
                        from scipy.ndimage import distance_transform_edt
                        indices = distance_transform_edt(mask, return_distances=False, return_indices=True)
                        elevation_data = elevation_data[tuple(indices)]
                
                # Resample to target size
                print(f"  Resampling to {target_size}x{target_size}...")
                
                from scipy.ndimage import zoom
                scale_y = target_size / elevation_data.shape[0]
                scale_x = target_size / elevation_data.shape[1]
                heightmap = zoom(elevation_data, (scale_y, scale_x), order=1)  # Bilinear interpolation
                
                # Get elevation statistics
                min_elev = np.nanmin(heightmap)
                max_elev = np.nanmax(heightmap)
                mean_elev = np.nanmean(heightmap)
                
                print(f"✓ Heightmap created:")
                print(f"  Size: {heightmap.shape}")
                print(f"  Min elevation: {min_elev:.1f}m")
                print(f"  Max elevation: {max_elev:.1f}m")
                print(f"  Mean elevation: {mean_elev:.1f}m")
                print(f"  Elevation range: {max_elev - min_elev:.1f}m")
                
                metadata['min_elevation'] = min_elev
                metadata['max_elevation'] = max_elev
                metadata['mean_elevation'] = mean_elev
                
                return heightmap.astype(np.float32), metadata
                
        except Exception as e:
            print(f"⚠ Error loading DEM: {e}")
            import traceback
            traceback.print_exc()
            return None, None
    
    def clean_cache(self):
        """Clean downloaded DEM cache"""
        try:
            cmd = ['eio', 'clean']
            subprocess.run(cmd, capture_output=True)
            print("✓ DEM cache cleaned")
        except:
            pass
