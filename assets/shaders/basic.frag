#version 330 core

// Basic pass-through fragment shader for Phase 1 testing

in vec3 vertexColor;
out vec4 FragColor;

void main()
{
    FragColor = vec4(vertexColor, 1.0);
}
