"""
Configuration file for Procedural Terrain Project
Contains location data, API keys, and rendering settings
"""

# ========== Location Settings ==========
# Landmannalaugar, Iceland - Rhyolite mountains in the Highlands
# Geology: Formed by Laugahraun lava field eruption (~1480 CE)
# Features: Colorful rhyolite, geothermal hot springs, glacial rivers
# Elevation: ~600m base, peaks ~800-1000m
# Note: NO active lava - last eruption over 500 years ago
LOCATION_NAME = "Landmannalaugar, Iceland"
LATITUDE = 63.9922
LONGITUDE = -19.0578

# ========== Weather API Settings ==========
# Get your free API key from: https://openweathermap.org/api
OPENWEATHER_API_KEY = "6fda7acc04b56b596862cf5f37ca2521"
WEATHER_API_KEY = OPENWEATHER_API_KEY  # Alias for convenience
WEATHER_UPDATE_INTERVAL = 600  # seconds (10 minutes)

# ========== Terrain Generation Settings ==========
TERRAIN_SIZE = 256  # Grid resolution (256x256 vertices for better performance)
TERRAIN_SCALE = 200.0  # World units (terrain spans -100 to +100)
HEIGHT_SCALE = 100.0  # Maximum terrain height

# Noise parameters for terrain generation
NOISE_SEED = 42
NOISE_OCTAVES = 6
NOISE_PERSISTENCE = 0.5
NOISE_LACUNARITY = 2.0
NOISE_SCALE = 0.02  # Frequency of noise

# Height thresholds for texture blending
WATER_LEVEL = 5.0
GRASS_HEIGHT = 20.0
ROCK_HEIGHT = 60.0
SNOW_HEIGHT = 70.0

# ========== Rendering Settings ==========
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Procedural Terrain - Landmannalaugar, Iceland"
TARGET_FPS = 60
VSYNC_ENABLED = True

# Camera settings
CAMERA_SPEED = 20.0
CAMERA_SENSITIVITY = 0.1
CAMERA_FOV = 75.0
CAMERA_NEAR = 0.1
CAMERA_FAR = 1000.0

# Initial camera position (positioned to view terrain)
CAMERA_START_POS = [0.0, 60.0, 120.0]  # Above and back from terrain
CAMERA_START_YAW = -90.0  # Looking forward (-Z direction)
CAMERA_START_PITCH = -25.0  # Looking down at terrain

# ========== Lighting Settings ==========
SUN_DIRECTION = [-0.3, -0.7, -0.5]  # Directional light vector
SUN_COLOR = [1.0, 0.95, 0.8]  # Warm sunlight
AMBIENT_STRENGTH = 0.3

# ========== Fog Settings ==========
FOG_COLOR = [0.7, 0.8, 0.9]  # Light blue-grey
FOG_DENSITY = 0.002  # Will be modified by weather humidity
FOG_ENABLED = True

# ========== Vegetation Settings ==========
TREE_DENSITY = 0.05  # Probability of tree placement
TREE_MIN_HEIGHT = 10.0
TREE_MAX_HEIGHT = 60.0
TREE_MAX_SLOPE = 0.5  # Maximum slope angle for tree placement

# ========== Water Settings ==========
WATER_COLOR = [0.1, 0.3, 0.5]
WATER_REFLECTIVITY = 0.6
WAVE_SPEED = 0.5
WAVE_AMPLITUDE = 0.3

# ========== Debug Settings ==========
DEBUG_MODE = False
SHOW_WIREFRAME = False
SHOW_NORMALS = False
PRINT_FPS = True
