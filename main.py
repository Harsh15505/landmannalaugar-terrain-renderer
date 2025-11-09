"""
Main entry point for Procedural Terrain Project
Real terrain with live weather visualization
"""

import sys
import time
import math
import glfw
import numpy as np
from OpenGL.GL import *

import config
from render.window import Window
from render.camera import Camera
from render.shaders import ShaderProgram
from render.particles import WeatherParticles
from terrain.generator import TerrainGenerator
from terrain.mesh import TerrainMesh
from terrain.textures import TextureManager
from weather.api import WeatherAPI


class TerrainApp:
    """Main application class"""
    
    def __init__(self):
        """Initialize application"""
        self.window = Window()
        self.camera = Camera()
        self.shader = None
        self.particle_shader = None
        self.terrain = None
        self.particles = None
        self.weather = None
        self.current_weather = None
        self.terrain_metadata = None  # Store metadata
        self.texture_manager = None  # Texture system
        self.terrain_textures = {}  # Terrain texture IDs
        self.use_textures = False  # Toggle between textured and vertex-colored terrain
        self.force_weather_effect = None  # Force specific weather effect (rain/snow)
        self.show_controls = False  # Show controls overlay
        
        # Weather update tracking
        self.last_weather_update = 0
        self.weather_update_interval = config.WEATHER_UPDATE_INTERVAL
        
        # Time of day simulation (0.0 = midnight, 0.5 = noon, 1.0 = midnight)
        self.time_of_day = 0.5  # Start at noon
        self.day_night_speed = 0.01  # Speed of day/night cycle
        self.auto_day_cycle = True  # Toggle automatic day/night
        self.use_real_time = True  # Use real Iceland time vs simulated
        
        # FPS tracking
        self.frame_count = 0
        self.fps_timer = 0.0
        
        # Setup callbacks
        self.window.set_key_callback(self._key_callback)
        self.window.set_mouse_callback(self._mouse_callback)
        self.window.capture_mouse(True)  # Capture mouse for camera control
        
        print(f"\n{'='*60}")
        print(f"  {config.LOCATION_NAME}")
        print(f"  Real Terrain with Live Weather")
        print(f"{'='*60}")
        print(f"Location: {config.LATITUDE}°N, {config.LONGITUDE}°W")
        print(f"Phase 2: Procedural Terrain Generation")
        print(f"{'='*60}\n")
        
        self._setup()
    
    def _setup(self):
        """Setup shaders, terrain, and weather"""
        # Load terrain shaders
        self.shader = ShaderProgram.from_files(
            'assets/shaders/terrain.vert',
            'assets/shaders/terrain.frag'
        )
        
        # Load particle shaders
        self.particle_shader = ShaderProgram.from_files(
            'assets/shaders/particle.vert',
            'assets/shaders/particle.frag'
        )
        
        # Initialize texture system
        self.texture_manager = TextureManager()
        self.terrain_textures = self.texture_manager.load_terrain_textures()
        
        # Generate terrain from REAL DEM data
        generator = TerrainGenerator(use_real_dem=True)
        heightmap, metadata = generator.generate_heightmap(
            lat=config.LATITUDE,
            lon=config.LONGITUDE
        )
        self.terrain_metadata = metadata  # Store metadata
        self.terrain = TerrainMesh(heightmap, metadata)
        
        # Initialize particle system (reduced for better performance)
        self.particles = WeatherParticles(particle_count=2000)
        
        # Initialize weather system
        self.weather = WeatherAPI()
        if self.weather.enabled:
            self.current_weather = self.weather.get_weather(
                config.LATITUDE,
                config.LONGITUDE
            )
        else:
            self.current_weather = self.weather._get_mock_weather()
            print("  Using mock weather data (no API key)")
        
        # Set initial time of day from real location time
        if self.current_weather and self.use_real_time:
            self.time_of_day = self.weather.get_real_time_of_day(self.current_weather)
            is_day = self.weather.is_daytime(self.current_weather)
            time_str = "DAY" if is_day else "NIGHT"
            hour = int(self.time_of_day * 24)
            print(f"  Real Iceland time: {hour:02d}:00 ({time_str})")
        
        print("\n✓ Real terrain system ready!")
        print("✓ Weather system initialized!")
        print("✓ Texture system initialized!")
        print("✓ Particle system initialized!")
        
        # Print current rendering mode
        if self.terrain.satellite_texture and self.terrain.satellite_texture.is_available():
            print("\n🎨 Currently using: REAL satellite imagery")
            print("  → Press X to switch to procedural multi-textures")
        else:
            print("\n🎨 Currently using: Procedural vertex colors")
            print("  → Press X to switch to procedural multi-textures")
        
        # Check if particles will auto-start
        if self.current_weather:
            temp = self.current_weather.get('temperature', 10)
            if temp < 2:
                print(f"\n❄️  Auto-snow enabled (temp: {temp}°C)")
                print("  → Snowflakes will appear automatically!")
                print("  → Press O to toggle manual control")
        
        print("\nControls:")
        print("  WASD    - Move camera")
        print("  Q/E     - Move up/down")
        print("  Mouse   - Look around")
        print("  Shift   - Speed boost")
        print("  Tab     - Toggle wireframe")
        print("  X       - Toggle textures (satellite ↔ procedural)")
        print("  C       - DISABLE satellite (show ONLY procedural)")
        print("  P       - Toggle RAIN particles")
        print("  O       - Toggle SNOW particles")
        print("  Ctrl+W  - Force weather update")
        print("  T       - Toggle day/night cycle")
        print("  R       - Toggle real-time vs simulated time")
        print("  N       - Advance time (night)")
        print("  M       - Reverse time (morning)")
        print("  ESC     - Exit")
        print("\n" + "="*60 + "\n")
    
    def _key_callback(self, window, key, scancode, action, mods):
        """Handle keyboard input"""
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(window, True)
        
        # Toggle controls overlay
        if key == glfw.KEY_CAPS_LOCK and action == glfw.PRESS:
            self.show_controls = not self.show_controls
            if self.show_controls:
                print("\n" + "="*60)
                print("🎮 CONTROLS OVERLAY")
                print("="*60)
                print("\n📷 CAMERA CONTROLS:")
                print("  WASD        - Move horizontally")
                print("  Q / E       - Move up / down")
                print("  Mouse       - Look around")
                print("  Shift       - Speed boost (2x)")
                print("\n🎨 VISUAL CONTROLS:")
                print("  Tab         - Wireframe mode")
                print("  X           - Texture mode (satellite ↔ procedural)")
                print("\n🌦️  WEATHER CONTROLS:")
                print("  P           - Toggle RAIN particles")
                print("  O           - Toggle SNOW particles")
                print("  Ctrl+W      - Force weather update")
                print("\n🌅 TIME CONTROLS:")
                print("  T           - Toggle auto day/night cycle")
                print("  R           - Toggle real-time vs simulated")
                print("  N           - Advance time")
                print("  M           - Reverse time")
                print("\n💡 OTHER:")
                print("  Caps Lock   - Toggle this help")
                print("  ESC         - Exit")
                print("="*60 + "\n")
            else:
                print("Controls hidden (press Caps Lock to show)")
        
        # Toggle wireframe mode
        if key == glfw.KEY_TAB and action == glfw.PRESS:
            current_mode = glGetIntegerv(GL_POLYGON_MODE)
            if current_mode[0] == GL_FILL:
                glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
                print("Wireframe mode: ON")
            else:
                glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
                print("Wireframe mode: OFF")
        
        # Toggle texture mode
        if key == glfw.KEY_X and action == glfw.PRESS:
            self.use_textures = not self.use_textures
            status = "ON" if self.use_textures else "OFF"
            if self.use_textures:
                print(f"\n🎨 Texture mode: {status}")
                print("  → Using procedural multi-texture blending")
                print("  → Triplanar mapping active (no UV stretching)")
            else:
                # Check if using satellite or procedural colors
                if self.terrain.satellite_texture and self.terrain.satellite_texture.is_available():
                    print(f"\n🎨 Texture mode: {status}")
                    print("  → Using REAL satellite imagery colors")
                    print("  → Current view shows actual terrain colors from space!")
                else:
                    print(f"\n🎨 Texture mode: {status}")
                    print("  → Using procedural vertex colors")
        
        # Force weather update
        if key == glfw.KEY_W and action == glfw.PRESS and mods == glfw.MOD_CONTROL:
            print("\n🌤️ Forcing weather update...")
            self.current_weather = self.weather.get_weather(
                config.LATITUDE,
                config.LONGITUDE,
                force_refresh=True
            )
        
        # Toggle day/night cycle
        if key == glfw.KEY_T and action == glfw.PRESS:
            self.auto_day_cycle = not self.auto_day_cycle
            status = "ON" if self.auto_day_cycle else "OFF"
            print(f"Day/Night cycle: {status}")
        
        # Toggle real-time vs simulated
        if key == glfw.KEY_R and action == glfw.PRESS:
            self.use_real_time = not self.use_real_time
            if self.use_real_time and self.current_weather:
                self.time_of_day = self.weather.get_real_time_of_day(self.current_weather)
                is_day = self.weather.is_daytime(self.current_weather)
                time_str = "DAY" if is_day else "NIGHT"
                print(f"Real Iceland time: {time_str}")
            else:
                print("Simulated time mode")
        
        # Manual time control
        if key == glfw.KEY_N and action == glfw.PRESS:
            self.use_real_time = False  # Switch to manual mode
            self.time_of_day = (self.time_of_day + 0.1) % 1.0
            hour = int(self.time_of_day * 24)
            print(f"Time: {hour:02d}:00")
        
        if key == glfw.KEY_M and action == glfw.PRESS:
            self.use_real_time = False  # Switch to manual mode
            self.time_of_day = (self.time_of_day - 0.1) % 1.0
            hour = int(self.time_of_day * 24)
            print(f"Time: {hour:02d}:00")
        
        # Toggle rain particles
        if key == glfw.KEY_P and action == glfw.PRESS:
            if self.force_weather_effect == "rain":
                self.force_weather_effect = None
                print("\n🌧️  Rain particles: OFF")
            else:
                self.force_weather_effect = "rain"
                print("\n🌧️  Rain particles: ON (5000 particles active)")
                print("  → Watch for falling rain streaks!")
        
        # Toggle snow particles
        if key == glfw.KEY_O and action == glfw.PRESS:
            if self.force_weather_effect == "snow":
                self.force_weather_effect = None
                print("\n❄️  Snow particles: OFF")
            else:
                self.force_weather_effect = "snow"
                print("\n❄️  Snow particles: ON (5000 particles active)")
                print("  → Watch for gentle falling snowflakes!")
        
        # Disable satellite texture completely (show ONLY procedural terrain)
        if key == glfw.KEY_C and action == glfw.PRESS:
            if self.terrain.satellite_texture and self.terrain.satellite_texture.is_available():
                # Properly disable satellite by clearing texture data
                self.terrain.satellite_texture.texture_data = None
                self.terrain.satellite_texture.texture_id = None
                self.use_textures = True  # Enable procedural textures
                print("\n🎨 Satellite texture DISABLED")
                print("  → Now showing ONLY procedurally generated terrain colors")
                print("  → This is what the code generates without satellite data!")
            else:
                print("\n⚠️  Satellite texture already disabled")
    
    def _mouse_callback(self, window, xpos, ypos):
        """Handle mouse movement"""
        self.camera.process_mouse_movement(xpos, ypos)
    
    def _update(self, delta_time: float):
        """Update game logic"""
        # Process camera movement
        self.camera.process_keyboard(self.window.window, delta_time)
        
        # Update day/night cycle
        if self.use_real_time and self.current_weather:
            # Use real Iceland time
            self.time_of_day = self.weather.get_real_time_of_day(self.current_weather)
        elif self.auto_day_cycle:
            # Use simulated time progression
            self.time_of_day += self.day_night_speed * delta_time
            self.time_of_day = self.time_of_day % 1.0  # Wrap around
        
        # Update particle system based on weather
        if self.particles and self.current_weather:
            # Determine weather type
            weather_type = "none"
            intensity = 0.0
            wind_speed = 0.0
            
            if self.force_weather_effect:
                # Manual override for demo
                weather_type = self.force_weather_effect
                intensity = 1.0
                wind_speed = 5.0
            else:
                # Auto-detect from API
                temp = self.current_weather.get('temperature', 10)
                conditions = self.current_weather.get('conditions', '').lower()
                wind_speed = self.current_weather.get('wind_speed', 0)
                
                if 'rain' in conditions or 'drizzle' in conditions:
                    weather_type = "rain"
                    intensity = 0.8
                elif 'snow' in conditions or (temp < 2 and 'precip' in conditions):
                    weather_type = "snow"
                    intensity = 0.7
                elif temp < 2:  # Snow when cold (increased threshold)
                    weather_type = "snow"
                    intensity = 0.5
            
            # Update particles
            self.particles.set_weather(weather_type, intensity, wind_speed)
            self.particles.update(delta_time, self.camera.position)
        
        # FPS counter
        if config.PRINT_FPS:
            self.fps_timer += delta_time
            self.frame_count += 1
            if self.fps_timer >= 1.0:
                print(f"FPS: {self.frame_count}")
                self.frame_count = 0
                self.fps_timer = 0.0
    
    def _render(self):
        """Render scene"""
        # Update background based on weather and time of day
        if self.current_weather:
            # Get weather-adjusted sky color
            sky_color = self.weather.get_sky_color(self.current_weather, time_of_day=self.time_of_day)
            glClearColor(*sky_color, 1.0)
        else:
            glClearColor(0.5, 0.7, 0.9, 1.0)  # Default sky blue
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Activate shader
        self.shader.use()
        
        # Set transformation matrices
        model = np.identity(4, dtype=np.float32)
        view = self.camera.get_view_matrix()
        projection = self.camera.get_projection_matrix(
            self.window.width / self.window.height
        )
        
        self.shader.set_mat4("model", model)
        self.shader.set_mat4("view", view)
        self.shader.set_mat4("projection", projection)
        
        # Set lighting uniforms
        self.shader.set_vec3("lightDir", config.SUN_DIRECTION)
        self.shader.set_vec3("lightColor", config.SUN_COLOR)
        self.shader.set_vec3("viewPos", tuple(self.camera.position))
        self.shader.set_float("ambientStrength", config.AMBIENT_STRENGTH)
        
        # Set weather/atmospheric uniforms
        if self.current_weather:
            fog_density = self.weather.get_fog_density(self.current_weather)
            fog_color = self.weather.get_sky_color(self.current_weather, self.time_of_day)
            cloud_coverage = self.current_weather['cloud_coverage'] / 100.0
            
            self.shader.set_float("fogDensity", fog_density * 0.003)  # Scale for distance
            self.shader.set_vec3("fogColor", fog_color)
            self.shader.set_float("cloudCoverage", cloud_coverage)
            self.shader.set_float("timeOfDay", self.time_of_day)
        else:
            # Default atmospheric values
            self.shader.set_float("fogDensity", 0.001)
            self.shader.set_vec3("fogColor", (0.7, 0.8, 0.9))
            self.shader.set_float("cloudCoverage", 0.3)
            self.shader.set_float("timeOfDay", self.time_of_day)
        
        # Texture uniforms
        using_satellite = self.terrain.satellite_texture and self.terrain.satellite_texture.is_available()
        self.shader.set_bool("useTextures", self.use_textures)
        self.shader.set_bool("useSatelliteTexture", using_satellite)
        
        # Bind terrain textures to texture units
        if self.use_textures:
            self.texture_manager.bind_texture('grass', 0)
            self.texture_manager.bind_texture('rock', 1)
            self.texture_manager.bind_texture('snow', 2)
            self.texture_manager.bind_texture('rhyolite', 3)
            self.texture_manager.bind_texture('sulfur', 4)
            
            self.shader.set_int("texGrass", 0)
            self.shader.set_int("texRock", 1)
            self.shader.set_int("texSnow", 2)
            self.shader.set_int("texRhyolite", 3)
            self.shader.set_int("texSulfur", 4)
        
        # Render terrain
        self.terrain.render()
        
        # Render weather particles (rain/snow)
        if self.particles and self.particles.get_weather_type() != "none":
            # Enable blending for transparency
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)  # Don't write to depth buffer
            
            self.particle_shader.use()
            
            # Set transformation matrices
            self.particle_shader.set_mat4("view", view)
            self.particle_shader.set_mat4("projection", projection)
            self.particle_shader.set_vec3("cameraPos", tuple(self.camera.position))
            
            # Set particle properties
            is_rain = self.particles.get_weather_type() == "rain"
            self.particle_shader.set_bool("isRain", is_rain)
            self.particle_shader.set_float("particleSize", 15.0 if is_rain else 12.0)  # Larger particles
            self.particle_shader.set_vec3("particleColor", (0.9, 0.95, 1.0) if is_rain else (1.0, 1.0, 1.0))  # Brighter
            self.particle_shader.set_float("particleAlpha", 0.85 if is_rain else 0.95)  # More opaque
            
            # Fog color for distance fade
            if self.current_weather:
                fog_color = self.weather.get_sky_color(self.current_weather, self.time_of_day)
                self.particle_shader.set_vec3("fogColor", fog_color)
            else:
                self.particle_shader.set_vec3("fogColor", (0.7, 0.8, 0.9))
            
            # Render particles
            self.particles.render()
            
            # Restore rendering state
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
    
    def _update_weather(self):
        """Periodically update weather data"""
        current_time = time.time()
        if current_time - self.last_weather_update > self.weather_update_interval:
            self.current_weather = self.weather.get_weather(
                config.LATITUDE,
                config.LONGITUDE
            )
            self.last_weather_update = current_time
    
    def run(self):
        """Main application loop"""
        print("Starting render loop...\n")
        
        while not self.window.should_close():
            delta_time = self.window.get_delta_time()
            
            # Update weather periodically
            self._update_weather()
            
            self._update(delta_time)
            self._render()
            
            self.window.update()
        
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up...")
        if self.terrain:
            self.terrain.cleanup()
        if self.particles:
            self.particles.cleanup()
        if self.shader:
            self.shader.delete()
        if self.particle_shader:
            self.particle_shader.delete()
        if self.texture_manager:
            self.texture_manager.cleanup()
        self.window.close()
        print("Goodbye!")


def main():
    """Entry point"""
    try:
        app = TerrainApp()
        app.run()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
