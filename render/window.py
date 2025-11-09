"""
OpenGL window setup using GLFW
Handles window creation, OpenGL context, and input
"""

import glfw
from OpenGL.GL import *
import sys
from typing import Callable, Optional

import config


class Window:
    """Manages GLFW window and OpenGL context"""
    
    def __init__(self, width: int = None, height: int = None, title: str = None):
        """
        Initialize GLFW window
        
        Args:
            width: Window width in pixels
            height: Window height in pixels
            title: Window title string
        """
        self.width = width or config.WINDOW_WIDTH
        self.height = height or config.WINDOW_HEIGHT
        self.title = title or config.WINDOW_TITLE
        self.window = None
        self.last_frame_time = 0.0
        self.delta_time = 0.0
        
        # Callbacks
        self.key_callback: Optional[Callable] = None
        self.mouse_callback: Optional[Callable] = None
        self.scroll_callback: Optional[Callable] = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize GLFW and create window"""
        # Initialize GLFW
        if not glfw.init():
            print("Failed to initialize GLFW")
            sys.exit(1)
        
        # Configure GLFW
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL_TRUE)  # For macOS
        glfw.window_hint(glfw.SAMPLES, 4)  # 4x MSAA
        
        # Create window
        self.window = glfw.create_window(
            self.width, self.height, self.title, None, None
        )
        
        if not self.window:
            print("Failed to create GLFW window")
            glfw.terminate()
            sys.exit(1)
        
        # Make context current
        glfw.make_context_current(self.window)
        
        # Enable V-Sync
        glfw.swap_interval(1 if config.VSYNC_ENABLED else 0)
        
        # Set up callbacks
        glfw.set_framebuffer_size_callback(self.window, self._framebuffer_size_callback)
        
        # Configure OpenGL
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)
        glEnable(GL_MULTISAMPLE)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_PROGRAM_POINT_SIZE)  # Enable point sprites for particles
        # Disable face culling for debugging
        # glEnable(GL_CULL_FACE)
        # glCullFace(GL_BACK)
        
        print(f"OpenGL Version: {glGetString(GL_VERSION).decode()}")
        print(f"GLSL Version: {glGetString(GL_SHADING_LANGUAGE_VERSION).decode()}")
        print(f"Renderer: {glGetString(GL_RENDERER).decode()}")
    
    def _framebuffer_size_callback(self, window, width, height):
        """Handle window resize"""
        self.width = width
        self.height = height
        glViewport(0, 0, width, height)
    
    def set_key_callback(self, callback: Callable):
        """Set keyboard input callback"""
        self.key_callback = callback
        glfw.set_key_callback(self.window, callback)
    
    def set_mouse_callback(self, callback: Callable):
        """Set mouse movement callback"""
        self.mouse_callback = callback
        glfw.set_cursor_pos_callback(self.window, callback)
    
    def set_scroll_callback(self, callback: Callable):
        """Set mouse scroll callback"""
        self.scroll_callback = callback
        glfw.set_scroll_callback(self.window, callback)
    
    def capture_mouse(self, capture: bool = True):
        """Capture/release mouse cursor"""
        mode = glfw.CURSOR_DISABLED if capture else glfw.CURSOR_NORMAL
        glfw.set_input_mode(self.window, glfw.CURSOR, mode)
    
    def should_close(self) -> bool:
        """Check if window should close"""
        return glfw.window_should_close(self.window)
    
    def update(self):
        """Update window (swap buffers and poll events)"""
        glfw.swap_buffers(self.window)
        glfw.poll_events()
        
        # Calculate delta time
        current_time = glfw.get_time()
        self.delta_time = current_time - self.last_frame_time
        self.last_frame_time = current_time
    
    def get_delta_time(self) -> float:
        """Get time since last frame in seconds"""
        return self.delta_time
    
    def get_key(self, key) -> bool:
        """Check if key is pressed"""
        return glfw.get_key(self.window, key) == glfw.PRESS
    
    def get_mouse_button(self, button) -> bool:
        """Check if mouse button is pressed"""
        return glfw.get_mouse_button(self.window, button) == glfw.PRESS
    
    def close(self):
        """Close window and cleanup"""
        glfw.terminate()
