"""
Texture management and loading system for terrain
Handles multi-texture blending, normal maps, and procedural textures
"""

import os
import numpy as np
from PIL import Image
from OpenGL.GL import *
import config


class TextureManager:
    """Manages texture loading and OpenGL texture objects"""
    
    def __init__(self):
        """Initialize texture manager"""
        self.textures = {}
        self.normal_maps = {}
        self.texture_path = "assets/textures"
        
        print(f"\n{'='*60}")
        print("Texture System Initialization")
        print(f"{'='*60}")
        
        # Ensure texture directory exists
        os.makedirs(self.texture_path, exist_ok=True)
        
    def load_texture(self, name: str, filepath: str, generate_mipmap: bool = True) -> int:
        """
        Load a texture from file
        
        Args:
            name: Identifier for the texture
            filepath: Path to image file
            generate_mipmap: Whether to generate mipmaps
            
        Returns:
            OpenGL texture ID, or 0 if failed
        """
        if name in self.textures:
            return self.textures[name]
        
        full_path = os.path.join(self.texture_path, filepath)
        
        # Check if file exists
        if not os.path.exists(full_path):
            print(f"⚠ Texture not found: {filepath}")
            # Generate procedural texture as fallback
            return self._generate_procedural_texture(name)
        
        try:
            # Load image
            img = Image.open(full_path)
            img = img.transpose(Image.FLIP_TOP_BOTTOM)  # OpenGL expects bottom-left origin
            
            # Convert to RGBA if needed
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            img_data = np.array(img, dtype=np.uint8)
            width, height = img.size
            
            # Create OpenGL texture
            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            
            # Upload texture data
            glTexImage2D(
                GL_TEXTURE_2D, 0, GL_RGBA,
                width, height, 0,
                GL_RGBA, GL_UNSIGNED_BYTE,
                img_data
            )
            
            # Set texture parameters
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, 
                          GL_LINEAR_MIPMAP_LINEAR if generate_mipmap else GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            
            # Generate mipmaps
            if generate_mipmap:
                glGenerateMipmap(GL_TEXTURE_2D)
            
            # Enable anisotropic filtering if available
            if glGetString(GL_EXTENSIONS) and b'GL_EXT_texture_filter_anisotropic' in glGetString(GL_EXTENSIONS):
                max_anisotropy = glGetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_ANISOTROPY_EXT, 
                              min(4.0, max_anisotropy))
            
            glBindTexture(GL_TEXTURE_2D, 0)
            
            self.textures[name] = texture_id
            print(f"✓ Loaded texture: {name} ({width}x{height}) → ID {texture_id}")
            return texture_id
            
        except Exception as e:
            print(f"✗ Error loading texture {filepath}: {e}")
            return self._generate_procedural_texture(name)
    
    def _generate_procedural_texture(self, name: str, size: int = 256) -> int:
        """
        Generate a procedural texture as fallback
        
        Args:
            name: Texture identifier (determines pattern)
            size: Texture size in pixels
            
        Returns:
            OpenGL texture ID
        """
        print(f"  → Generating procedural {name} texture...")
        
        # Generate different patterns based on name
        img_data = np.zeros((size, size, 4), dtype=np.uint8)
        
        if 'grass' in name.lower():
            # Green grass with variation
            for y in range(size):
                for x in range(size):
                    noise = (np.sin(x * 0.1) + np.cos(y * 0.1)) * 20
                    img_data[y, x] = [40 + noise, 80 + noise, 30, 255]
                    
        elif 'rock' in name.lower() or 'stone' in name.lower():
            # Gray rock with variation
            for y in range(size):
                for x in range(size):
                    noise = (np.sin(x * 0.05 + y * 0.07) * 30 + 
                           np.cos(x * 0.13 - y * 0.09) * 20)
                    gray = 100 + noise
                    img_data[y, x] = [gray, gray, gray * 0.95, 255]
                    
        elif 'snow' in name.lower():
            # White snow with subtle blue tint
            for y in range(size):
                for x in range(size):
                    noise = np.sin(x * 0.2) * np.cos(y * 0.2) * 10
                    img_data[y, x] = [240 + noise, 240 + noise, 250 + noise, 255]
                    
        elif 'rhyolite' in name.lower() or 'rust' in name.lower():
            # Rust-colored rhyolite (Landmannalaugar signature)
            for y in range(size):
                for x in range(size):
                    noise = (np.sin(x * 0.08 + y * 0.12) * 25 + 
                           np.cos(x * 0.15 - y * 0.11) * 15)
                    img_data[y, x] = [140 + noise, 70 + noise, 50, 255]
                    
        elif 'sulfur' in name.lower() or 'yellow' in name.lower():
            # Yellow-green sulfur deposits
            for y in range(size):
                for x in range(size):
                    noise = np.sin(x * 0.1 + y * 0.1) * 20
                    img_data[y, x] = [180 + noise, 170 + noise, 80, 255]
        else:
            # Default gray checkerboard
            for y in range(size):
                for x in range(size):
                    if (x // 32 + y // 32) % 2 == 0:
                        img_data[y, x] = [200, 200, 200, 255]
                    else:
                        img_data[y, x] = [150, 150, 150, 255]
        
        # Create OpenGL texture
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        glTexImage2D(
            GL_TEXTURE_2D, 0, GL_RGBA,
            size, size, 0,
            GL_RGBA, GL_UNSIGNED_BYTE,
            img_data
        )
        
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        
        glGenerateMipmap(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, 0)
        
        self.textures[name] = texture_id
        print(f"  ✓ Generated procedural {name} → ID {texture_id}")
        return texture_id
    
    def load_terrain_textures(self):
        """
        Load all terrain textures
        Returns dict of texture IDs
        """
        print("\nLoading terrain texture pack...")
        
        textures = {
            'grass': self.load_texture('grass', 'grass.png'),
            'rock': self.load_texture('rock', 'rock.png'),
            'snow': self.load_texture('snow', 'snow.png'),
            'rhyolite': self.load_texture('rhyolite', 'rhyolite.png'),
            'sulfur': self.load_texture('sulfur', 'sulfur.png'),
            'sand': self.load_texture('sand', 'sand.png'),
        }
        
        print(f"\n✓ Terrain texture pack ready ({len(textures)} textures)")
        return textures
    
    def load_normal_map(self, name: str, filepath: str) -> int:
        """
        Load a normal map for detail
        
        Args:
            name: Identifier for the normal map
            filepath: Path to normal map image
            
        Returns:
            OpenGL texture ID
        """
        if name in self.normal_maps:
            return self.normal_maps[name]
        
        full_path = os.path.join(self.texture_path, filepath)
        
        if not os.path.exists(full_path):
            print(f"⚠ Normal map not found: {filepath}")
            return 0
        
        try:
            img = Image.open(full_path)
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
            
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            img_data = np.array(img, dtype=np.uint8)
            width, height = img.size
            
            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            
            glTexImage2D(
                GL_TEXTURE_2D, 0, GL_RGB,
                width, height, 0,
                GL_RGB, GL_UNSIGNED_BYTE,
                img_data
            )
            
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            
            glGenerateMipmap(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, 0)
            
            self.normal_maps[name] = texture_id
            print(f"✓ Loaded normal map: {name} → ID {texture_id}")
            return texture_id
            
        except Exception as e:
            print(f"✗ Error loading normal map {filepath}: {e}")
            return 0
    
    def bind_texture(self, name: str, unit: int = 0):
        """
        Bind a texture to a specific texture unit
        
        Args:
            name: Texture identifier
            unit: Texture unit (0-31)
        """
        if name in self.textures:
            glActiveTexture(GL_TEXTURE0 + unit)
            glBindTexture(GL_TEXTURE_2D, self.textures[name])
        elif name in self.normal_maps:
            glActiveTexture(GL_TEXTURE0 + unit)
            glBindTexture(GL_TEXTURE_2D, self.normal_maps[name])
    
    def get_texture_id(self, name: str) -> int:
        """Get texture ID by name"""
        return self.textures.get(name, 0)
    
    def cleanup(self):
        """Delete all OpenGL textures"""
        all_textures = list(self.textures.values()) + list(self.normal_maps.values())
        if all_textures:
            glDeleteTextures(len(all_textures), all_textures)
        self.textures.clear()
        self.normal_maps.clear()
        print("✓ Textures cleaned up")


if __name__ == "__main__":
    # Test texture system
    print("Texture Manager Test")
    print("=" * 60)
    
    # This would normally run after OpenGL context creation
    print("\n⚠ Note: Requires active OpenGL context")
    print("  Run from main.py to test properly")
