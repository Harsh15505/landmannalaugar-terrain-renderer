"""
Weather particle systems for rain and snow
GPU-accelerated particle rendering with instancing
"""

import numpy as np
from OpenGL.GL import *
import glfw
import ctypes
import config


class WeatherParticles:
    """Manages rain and snow particle systems"""
    
    def __init__(self, particle_count: int = 5000):
        """
        Initialize particle system
        
        Args:
            particle_count: Number of particles to simulate
        """
        self.particle_count = particle_count
        self.particles = None
        self.velocities = None
        
        # Particle properties
        self.spawn_area = 150.0  # Spawn radius around camera
        self.spawn_height = 100.0  # Height above camera
        self.respawn_threshold = -10.0  # Respawn when below this height
        
        # Weather type
        self.weather_type = "none"  # "rain", "snow", or "none"
        self.intensity = 1.0  # 0.0 to 1.0
        
        # OpenGL buffers
        self.vao = None
        self.vbo = None
        
        self._generate_particles()
        self._setup_gl_buffers()
        
        print(f"✓ Particle system initialized ({particle_count} particles)")
    
    def _generate_particles(self):
        """Generate initial particle positions and velocities"""
        # Random positions in a box around origin
        self.particles = np.random.uniform(
            [-self.spawn_area, 0, -self.spawn_area],
            [self.spawn_area, self.spawn_height, self.spawn_area],
            size=(self.particle_count, 3)
        ).astype(np.float32)
        
        # Velocities (will be set based on weather type)
        self.velocities = np.zeros((self.particle_count, 3), dtype=np.float32)
    
    def _setup_gl_buffers(self):
        """Create OpenGL buffers for particle rendering"""
        # Create VAO and VBO
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        
        glBindVertexArray(self.vao)
        
        # Upload particle positions
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, self.particles.nbytes, self.particles, GL_DYNAMIC_DRAW)
        
        # Position attribute (location = 0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        glBindVertexArray(0)
    
    def set_weather(self, weather_type: str, intensity: float = 1.0, wind_speed: float = 0.0, wind_dir: tuple = (1, 0, 0)):
        """
        Set weather type and intensity
        
        Args:
            weather_type: "rain", "snow", or "none"
            intensity: 0.0 to 1.0 (affects particle count and speed)
            wind_speed: Wind speed in m/s
            wind_dir: Wind direction (normalized vector)
        """
        self.weather_type = weather_type
        self.intensity = max(0.0, min(1.0, intensity))
        
        # Set velocities based on weather type
        if weather_type == "rain":
            # Rain falls straight down fast
            self.velocities[:, 0] = np.random.uniform(-1, 1, self.particle_count) + wind_speed * wind_dir[0] * 0.5
            self.velocities[:, 1] = np.random.uniform(-40, -30, self.particle_count) * self.intensity
            self.velocities[:, 2] = np.random.uniform(-1, 1, self.particle_count) + wind_speed * wind_dir[2] * 0.5
            
        elif weather_type == "snow":
            # Snow falls slowly and drifts
            self.velocities[:, 0] = np.random.uniform(-2, 2, self.particle_count) + wind_speed * wind_dir[0]
            self.velocities[:, 1] = np.random.uniform(-8, -3, self.particle_count) * self.intensity
            self.velocities[:, 2] = np.random.uniform(-2, 2, self.particle_count) + wind_speed * wind_dir[2]
            
        else:
            # No weather
            self.velocities[:, :] = 0.0
    
    def update(self, delta_time: float, camera_pos: np.ndarray):
        """
        Update particle positions
        
        Args:
            delta_time: Time since last frame
            camera_pos: Camera position for particle spawning
        """
        if self.weather_type == "none" or self.intensity <= 0.0:
            return
        
        # Update positions based on velocity
        self.particles += self.velocities * delta_time
        
        # Add wind turbulence (sine wave for drift effect)
        if self.weather_type == "snow":
            time = glfw.get_time()
            turbulence = np.sin(self.particles[:, 0] * 0.1 + time) * 0.5
            self.particles[:, 0] += turbulence * delta_time
        
        # Respawn particles that fell too low or moved too far
        for i in range(self.particle_count):
            # Check if particle is below threshold
            if self.particles[i, 1] < camera_pos[1] + self.respawn_threshold:
                self._respawn_particle(i, camera_pos)
            
            # Check if particle moved too far from camera (XZ plane)
            dist_xz = np.sqrt(
                (self.particles[i, 0] - camera_pos[0])**2 + 
                (self.particles[i, 2] - camera_pos[2])**2
            )
            if dist_xz > self.spawn_area:
                self._respawn_particle(i, camera_pos)
        
        # Update GPU buffer
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferSubData(GL_ARRAY_BUFFER, 0, self.particles.nbytes, self.particles)
        glBindBuffer(GL_ARRAY_BUFFER, 0)
    
    def _respawn_particle(self, index: int, camera_pos: np.ndarray):
        """Respawn a single particle near camera"""
        # Spawn above camera in random XZ position
        self.particles[index, 0] = camera_pos[0] + np.random.uniform(-self.spawn_area, self.spawn_area)
        self.particles[index, 1] = camera_pos[1] + np.random.uniform(self.spawn_height * 0.5, self.spawn_height)
        self.particles[index, 2] = camera_pos[2] + np.random.uniform(-self.spawn_area, self.spawn_area)
    
    def render(self):
        """Render particles (call this with particle shader active)"""
        if self.weather_type == "none" or self.intensity <= 0.0:
            return
        
        # Calculate visible particle count based on intensity
        visible_count = int(self.particle_count * self.intensity)
        
        glBindVertexArray(self.vao)
        glDrawArrays(GL_POINTS, 0, visible_count)
        glBindVertexArray(0)
    
    def get_weather_type(self) -> str:
        """Get current weather type"""
        return self.weather_type
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])
        print("✓ Particle system cleaned up")
