"""
Free-fly camera implementation with WASD movement and mouse look
Uses view and projection matrices for 3D rendering
"""

import numpy as np
import glfw
from typing import Tuple

import config


class Camera:
    """First-person free-fly camera"""
    
    def __init__(self, position: list = None, yaw: float = None, pitch: float = None):
        """
        Initialize camera
        
        Args:
            position: [x, y, z] starting position
            yaw: Horizontal rotation (degrees)
            pitch: Vertical rotation (degrees)
        """
        self.position = np.array(position or config.CAMERA_START_POS, dtype=np.float32)
        self.yaw = yaw if yaw is not None else config.CAMERA_START_YAW
        self.pitch = pitch if pitch is not None else config.CAMERA_START_PITCH
        
        # Camera vectors
        self.front = np.array([0.0, 0.0, -1.0], dtype=np.float32)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        self.right = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        self.world_up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        
        # Camera settings
        self.movement_speed = config.CAMERA_SPEED
        self.mouse_sensitivity = config.CAMERA_SENSITIVITY
        self.fov = config.CAMERA_FOV
        
        # Mouse tracking
        self.last_mouse_x = 0.0
        self.last_mouse_y = 0.0
        self.first_mouse = True
        
        self._update_camera_vectors()
    
    def _update_camera_vectors(self):
        """Update camera direction vectors based on yaw and pitch"""
        # Calculate new front vector
        front = np.array([
            np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)),
            np.sin(np.radians(self.pitch)),
            np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch))
        ], dtype=np.float32)
        
        self.front = front / np.linalg.norm(front)
        
        # Recalculate right and up vectors
        self.right = np.cross(self.front, self.world_up)
        self.right = self.right / np.linalg.norm(self.right)
        
        self.up = np.cross(self.right, self.front)
        self.up = self.up / np.linalg.norm(self.up)
    
    def get_view_matrix(self) -> np.ndarray:
        """
        Calculate view matrix (camera transformation)
        Returns 4x4 view matrix
        """
        return self._look_at(self.position, self.position + self.front, self.up)
    
    def get_projection_matrix(self, aspect_ratio: float) -> np.ndarray:
        """
        Calculate perspective projection matrix
        
        Args:
            aspect_ratio: Width/height ratio
        
        Returns:
            4x4 projection matrix
        """
        return self._perspective(
            np.radians(self.fov),
            aspect_ratio,
            config.CAMERA_NEAR,
            config.CAMERA_FAR
        )
    
    def process_keyboard(self, window, delta_time: float):
        """
        Handle keyboard input for camera movement (WASD + Q/E)
        
        Args:
            window: GLFW window object
            delta_time: Time since last frame
        """
        velocity = self.movement_speed * delta_time
        
        # Forward/Backward (W/S)
        if glfw.get_key(window, glfw.KEY_W) == glfw.PRESS:
            self.position += self.front * velocity
        if glfw.get_key(window, glfw.KEY_S) == glfw.PRESS:
            self.position -= self.front * velocity
        
        # Left/Right (A/D)
        if glfw.get_key(window, glfw.KEY_A) == glfw.PRESS:
            self.position -= self.right * velocity
        if glfw.get_key(window, glfw.KEY_D) == glfw.PRESS:
            self.position += self.right * velocity
        
        # Up/Down (Q/E)
        if glfw.get_key(window, glfw.KEY_Q) == glfw.PRESS:
            self.position -= self.world_up * velocity
        if glfw.get_key(window, glfw.KEY_E) == glfw.PRESS:
            self.position += self.world_up * velocity
        
        # Speed boost (Left Shift)
        if glfw.get_key(window, glfw.KEY_LEFT_SHIFT) == glfw.PRESS:
            self.movement_speed = config.CAMERA_SPEED * 2.0
        else:
            self.movement_speed = config.CAMERA_SPEED
    
    def process_mouse_movement(self, xpos: float, ypos: float):
        """
        Handle mouse movement for camera rotation
        
        Args:
            xpos: Mouse X position
            ypos: Mouse Y position
        """
        if self.first_mouse:
            self.last_mouse_x = xpos
            self.last_mouse_y = ypos
            self.first_mouse = False
        
        # Calculate offset
        xoffset = xpos - self.last_mouse_x
        yoffset = self.last_mouse_y - ypos  # Reversed (y-coordinates go bottom to top)
        
        self.last_mouse_x = xpos
        self.last_mouse_y = ypos
        
        # Apply sensitivity
        xoffset *= self.mouse_sensitivity
        yoffset *= self.mouse_sensitivity
        
        # Update angles
        self.yaw += xoffset
        self.pitch += yoffset
        
        # Constrain pitch to avoid gimbal lock
        self.pitch = np.clip(self.pitch, -89.0, 89.0)
        
        # Update camera vectors
        self._update_camera_vectors()
    
    def process_mouse_scroll(self, yoffset: float):
        """
        Handle mouse scroll for FOV zoom
        
        Args:
            yoffset: Scroll offset
        """
        self.fov -= yoffset
        self.fov = np.clip(self.fov, 10.0, 120.0)
    
    # ========== Matrix Math Utilities ==========
    
    @staticmethod
    def _look_at(eye: np.ndarray, center: np.ndarray, up: np.ndarray) -> np.ndarray:
        """
        Create view matrix (lookAt)
        
        Args:
            eye: Camera position
            center: Look-at target
            up: Up vector
        
        Returns:
            4x4 view matrix
        """
        f = center - eye
        f = f / np.linalg.norm(f)
        
        s = np.cross(f, up)
        s = s / np.linalg.norm(s)
        
        u = np.cross(s, f)
        
        result = np.identity(4, dtype=np.float32)
        result[0, 0] = s[0]
        result[1, 0] = s[1]
        result[2, 0] = s[2]
        result[0, 1] = u[0]
        result[1, 1] = u[1]
        result[2, 1] = u[2]
        result[0, 2] = -f[0]
        result[1, 2] = -f[1]
        result[2, 2] = -f[2]
        result[3, 0] = -np.dot(s, eye)
        result[3, 1] = -np.dot(u, eye)
        result[3, 2] = np.dot(f, eye)
        
        return result
    
    @staticmethod
    def _perspective(fovy: float, aspect: float, near: float, far: float) -> np.ndarray:
        """
        Create perspective projection matrix
        
        Args:
            fovy: Field of view (radians)
            aspect: Aspect ratio (width/height)
            near: Near clipping plane
            far: Far clipping plane
        
        Returns:
            4x4 projection matrix (column-major for OpenGL)
        """
        f = 1.0 / np.tan(fovy / 2.0)
        
        result = np.zeros((4, 4), dtype=np.float32)
        result[0, 0] = f / aspect
        result[1, 1] = f
        result[2, 2] = (far + near) / (near - far)
        result[2, 3] = -1.0
        result[3, 2] = (2.0 * far * near) / (near - far)
        
        return result
