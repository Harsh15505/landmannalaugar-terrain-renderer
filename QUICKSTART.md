# Quick Start Guide

## Installation (3 steps)

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **(Optional) Add Weather API Key**:
   - Get free key from: https://openweathermap.org/api
   - Edit `config.py`, line 17: `OPENWEATHER_API_KEY = "your_key_here"`

3. **Run**:
```bash
python main.py
```

## First Launch

When you run the app, you'll see:
- Terrain loading (takes 2-3 seconds)
- Real satellite texture from Iceland
- Live weather data (if API key provided)
- Snow particles if temperature < 2°C

## Basic Controls

- **WASD** - Fly around
- **Mouse** - Look around
- **Q/E** - Up/down
- **Tab** - Wireframe mode
- **X** - Toggle textures
- **ESC** - Exit

## Troubleshooting

**Black screen?**
- Check OpenGL version: `python -c "import OpenGL; print(OpenGL.__version__)"`
- Update GPU drivers

**Low FPS?**
- Reduce terrain size in `config.py`: `TERRAIN_SIZE = 128`
- Disable particles: Press O to turn off snow

**No satellite texture?**
- First run downloads it (may take 10-20 seconds)
- Cached in `assets/textures/satellite_texture.png`

## What to Try

1. Press **X** to see procedural textures
2. Press **C** to disable satellite completely
3. Press **P** for rain, **O** for snow
4. Press **N/M** to change time of day
5. Press **Tab** to see the wireframe mesh

Enjoy! 🏔️
