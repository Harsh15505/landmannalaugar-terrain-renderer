"""
Shader compilation and management
Handles GLSL shader loading, compilation, and uniform setting
"""

from OpenGL.GL import *
import numpy as np
from typing import Dict, Tuple
import os


class ShaderProgram:
    """GLSL shader program wrapper"""
    
    def __init__(self, vertex_source: str = None, fragment_source: str = None):
        """
        Initialize shader program
        
        Args:
            vertex_source: Vertex shader source code
            fragment_source: Fragment shader source code
        """
        self.program_id = None
        self.uniform_cache: Dict[str, int] = {}
        
        if vertex_source and fragment_source:
            self.compile(vertex_source, fragment_source)
    
    @staticmethod
    def from_files(vertex_path: str, fragment_path: str) -> 'ShaderProgram':
        """
        Load shader from files
        
        Args:
            vertex_path: Path to vertex shader file
            fragment_path: Path to fragment shader file
        
        Returns:
            Compiled shader program
        """
        with open(vertex_path, 'r') as f:
            vertex_source = f.read()
        
        with open(fragment_path, 'r') as f:
            fragment_source = f.read()
        
        return ShaderProgram(vertex_source, fragment_source)
    
    def compile(self, vertex_source: str, fragment_source: str):
        """
        Compile vertex and fragment shaders
        
        Args:
            vertex_source: Vertex shader GLSL code
            fragment_source: Fragment shader GLSL code
        """
        # Compile vertex shader
        vertex_shader = self._compile_shader(vertex_source, GL_VERTEX_SHADER)
        
        # Compile fragment shader
        fragment_shader = self._compile_shader(fragment_source, GL_FRAGMENT_SHADER)
        
        # Link program
        self.program_id = glCreateProgram()
        glAttachShader(self.program_id, vertex_shader)
        glAttachShader(self.program_id, fragment_shader)
        glLinkProgram(self.program_id)
        
        # Check for linking errors
        if not glGetProgramiv(self.program_id, GL_LINK_STATUS):
            error = glGetProgramInfoLog(self.program_id).decode()
            raise RuntimeError(f"Shader program linking failed:\n{error}")
        
        # Clean up shaders (they're linked into program now)
        glDeleteShader(vertex_shader)
        glDeleteShader(fragment_shader)
        
        print(f"Shader program compiled successfully (ID: {self.program_id})")
    
    @staticmethod
    def _compile_shader(source: str, shader_type) -> int:
        """
        Compile individual shader
        
        Args:
            source: Shader source code
            shader_type: GL_VERTEX_SHADER or GL_FRAGMENT_SHADER
        
        Returns:
            Shader ID
        """
        shader = glCreateShader(shader_type)
        glShaderSource(shader, source)
        glCompileShader(shader)
        
        # Check for compilation errors
        if not glGetShaderiv(shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(shader).decode()
            shader_name = "Vertex" if shader_type == GL_VERTEX_SHADER else "Fragment"
            raise RuntimeError(f"{shader_name} shader compilation failed:\n{error}")
        
        return shader
    
    def use(self):
        """Activate this shader program"""
        glUseProgram(self.program_id)
    
    def _get_uniform_location(self, name: str) -> int:
        """
        Get uniform location (with caching)
        
        Args:
            name: Uniform variable name
        
        Returns:
            Uniform location
        """
        if name not in self.uniform_cache:
            location = glGetUniformLocation(self.program_id, name)
            if location == -1:
                print(f"Warning: Uniform '{name}' not found in shader")
            self.uniform_cache[name] = location
        
        return self.uniform_cache[name]
    
    # ========== Uniform Setters ==========
    
    def set_bool(self, name: str, value: bool):
        """Set boolean uniform"""
        location = self._get_uniform_location(name)
        glUniform1i(location, int(value))
    
    def set_int(self, name: str, value: int):
        """Set integer uniform"""
        location = self._get_uniform_location(name)
        glUniform1i(location, value)
    
    def set_float(self, name: str, value: float):
        """Set float uniform"""
        location = self._get_uniform_location(name)
        glUniform1f(location, value)
    
    def set_vec3(self, name: str, value: Tuple[float, float, float]):
        """Set vec3 uniform"""
        location = self._get_uniform_location(name)
        glUniform3f(location, *value)
    
    def set_vec4(self, name: str, value: Tuple[float, float, float, float]):
        """Set vec4 uniform"""
        location = self._get_uniform_location(name)
        glUniform4f(location, *value)
    
    def set_mat4(self, name: str, matrix: np.ndarray):
        """Set mat4 uniform"""
        location = self._get_uniform_location(name)
        glUniformMatrix4fv(location, 1, GL_FALSE, matrix)
    
    def delete(self):
        """Delete shader program"""
        if self.program_id:
            glDeleteProgram(self.program_id)
            self.program_id = None
