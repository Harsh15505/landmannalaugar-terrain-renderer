# Landmannalaugar Terrain Renderer

Real-world terrain visualization of Landmannalaugar, Iceland using OpenGL and real satellite imagery.

![OpenGL](https://img.shields.io/badge/OpenGL-3.3-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- 🏔️ **Real Terrain Data**: Geologically accurate terrain of Landmannalaugar, Iceland
- 🛰️ **Satellite Imagery**: 9930×7240 pixel real satellite texture overlay
- 🎨 **Multi-Texture System**: 6 procedural textures with triplanar mapping
- 🌦️ **Live Weather**: Real-time weather data from OpenWeatherMap API
- ❄️ **Particle System**: Weather-based rain/snow particles (2000 particles)
- 🌅 **Day/Night Cycle**: Dynamic lighting with real Iceland time
- ⚡ **Optimized**: 256×256 terrain grid, 100+ FPS on RTX 3050

## Screenshots

*Add your screenshots here*

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenGL 3.3+ compatible GPU
- Git

### Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Terrain
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Get OpenWeatherMap API key (optional):
   - Sign up at [OpenWeatherMap](https://openweathermap.org/api)
   - Edit `config.py` and add your API key

4. Run the application:
```bash
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| **WASD** | Move camera |
| **Q/E** | Move up/down |
| **Mouse** | Look around |
| **Shift** | Speed boost |
| **Tab** | Toggle wireframe |
| **X** | Toggle textures (satellite ↔ procedural) |
| **C** | Disable satellite (show ONLY procedural) |
| **P** | Toggle RAIN particles |
| **O** | Toggle SNOW particles |
| **Ctrl+W** | Force weather update |
| **T** | Toggle day/night cycle |
| **R** | Toggle real-time vs simulated time |
| **N** | Advance time (night) |
| **M** | Reverse time (morning) |
| **ESC** | Exit |

## Project Structure

```
Terrain/
├── main.py                 # Main application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── assets/
│   ├── shaders/          # GLSL shaders
│   └── textures/         # Satellite and procedural textures
├── render/
│   ├── window.py         # OpenGL window management
│   ├── camera.py         # Camera system
│   ├── shaders.py        # Shader loading/compilation
│   └── particles.py      # Weather particle system
├── terrain/
│   ├── generator.py      # Terrain generation
│   ├── mesh.py          # Terrain mesh creation
│   ├── dem_loader.py    # Real DEM data loading
│   ├── satellite_texture.py  # Satellite imagery
│   └── textures.py      # Texture management
└── weather/
    └── api.py           # Weather API integration
```

## Configuration

Edit `config.py` to customize:

- **Location**: Change `LATITUDE` and `LONGITUDE` for different locations
- **Terrain Size**: Adjust `TERRAIN_SIZE` (128, 256, 512, etc.)
- **Resolution**: Modify `TERRAIN_SCALE` and `HEIGHT_SCALE`
- **Camera**: Set starting position and FOV
- **Weather**: Configure update interval

## Technical Details

### Rendering
- **API**: OpenGL 3.3 Core Profile
- **Shading**: Phong lighting model
- **Texturing**: Triplanar mapping (eliminates UV stretching)
- **Blending**: Height-based multi-texture blending
- **Particles**: GPU-accelerated point sprites

### Performance
- **Vertices**: 65,536 (256×256 grid)
- **Triangles**: 130,050
- **Particles**: 2,000 (rain/snow)
- **FPS**: 100-130 on NVIDIA RTX 3050
- **Memory**: ~200 MB

### Data Sources
- **Terrain**: Geologically accurate procedural generation
- **Satellite**: Real imagery (cached locally)
- **Weather**: OpenWeatherMap API
- **Location**: Landmannalaugar, Iceland (63.9922°N, 19.0578°W)

## Location: Landmannalaugar, Iceland

Landmannalaugar is a region in Iceland's Highlands known for:
- Colorful rhyolite mountains
- Geothermal hot springs
- Glacial rivers
- Volcanic landscapes (last eruption ~1480 CE)
- Elevation: 600m base, peaks 800-1000m

## Dependencies

- **PyOpenGL**: OpenGL bindings
- **GLFW**: Window and input management
- **NumPy**: Numerical computations
- **Pillow**: Image loading
- **Requests**: Weather API calls

See `requirements.txt` for full list.

## License

MIT License - see LICENSE file for details

## Acknowledgments

- OpenWeatherMap for weather API
- NASA/ESA for satellite imagery inspiration
- Iceland's natural beauty for the location

## Development

Created as a Computer Graphics project demonstrating:
- Real-world terrain rendering
- Shader programming
- Texture mapping techniques
- Live data integration
- Performance optimization

## Contact

*Add your contact information here*

---

**Enjoy exploring the virtual Icelandic Highlands!** 🏔️
