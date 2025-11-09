"""
Ultra-simple test - just render a triangle in screen space
No transformations, no camera, just raw OpenGL
"""

import glfw
from OpenGL.GL import *
import numpy as np
import ctypes

# Initialize GLFW
if not glfw.init():
    exit(1)

# Create window
window = glfw.create_window(800, 600, "Simple Test", None, None)
if not window:
    glfw.terminate()
    exit(1)

glfw.make_context_current(window)

# Simple shaders (no transformations)
vertex_shader_source = """
#version 330 core
layout (location = 0) in vec3 aPos;
layout (location = 1) in vec3 aColor;
out vec3 color;
void main() {
    gl_Position = vec4(aPos, 1.0);
    color = aColor;
}
"""

fragment_shader_source = """
#version 330 core
in vec3 color;
out vec4 FragColor;
void main() {
    FragColor = vec4(color, 1.0);
}
"""

# Compile shaders
vertex_shader = glCreateShader(GL_VERTEX_SHADER)
glShaderSource(vertex_shader, vertex_shader_source)
glCompileShader(vertex_shader)

fragment_shader = glCreateShader(GL_FRAGMENT_SHADER)
glShaderSource(fragment_shader, fragment_shader_source)
glCompileShader(fragment_shader)

shader_program = glCreateProgram()
glAttachShader(shader_program, vertex_shader)
glAttachShader(shader_program, fragment_shader)
glLinkProgram(shader_program)

glDeleteShader(vertex_shader)
glDeleteShader(fragment_shader)

# Triangle vertices (in normalized device coordinates -1 to 1)
vertices = np.array([
    # Positions      # Colors
     0.0,  0.5, 0.0,  1.0, 0.0, 0.0,  # Top (red)
    -0.5, -0.5, 0.0,  0.0, 1.0, 0.0,  # Bottom-left (green)
     0.5, -0.5, 0.0,  0.0, 0.0, 1.0,  # Bottom-right (blue)
], dtype=np.float32)

# Create VAO and VBO
vao = glGenVertexArrays(1)
vbo = glGenBuffers(1)

glBindVertexArray(vao)
glBindBuffer(GL_ARRAY_BUFFER, vbo)
glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

# Position attribute
glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 6 * 4, ctypes.c_void_p(0))
glEnableVertexAttribArray(0)

# Color attribute
glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 6 * 4, ctypes.c_void_p(3 * 4))
glEnableVertexAttribArray(1)

glBindVertexArray(0)

print("=" * 50)
print("SIMPLE TEST - Should show a colored triangle")
print("If you see a triangle, OpenGL is working!")
print("Press ESC to exit")
print("=" * 50)

# Render loop
while not glfw.window_should_close(window):
    # Clear with bright color so you know window is working
    glClearColor(0.2, 0.3, 0.4, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)
    
    # Draw triangle
    glUseProgram(shader_program)
    glBindVertexArray(vao)
    glDrawArrays(GL_TRIANGLES, 0, 3)
    
    # Swap and poll
    glfw.swap_buffers(window)
    glfw.poll_events()
    
    # ESC to exit
    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        break

glfw.terminate()
print("Test complete!")
