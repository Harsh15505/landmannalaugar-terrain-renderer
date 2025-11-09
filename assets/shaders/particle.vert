#version 330 core

// Particle vertex shader
layout (location = 0) in vec3 aPos;

out vec3 ParticlePos;
out float DistanceFromCamera;

uniform mat4 view;
uniform mat4 projection;
uniform vec3 cameraPos;
uniform float particleSize;

void main()
{
    ParticlePos = aPos;
    
    // Calculate distance for fade-out
    DistanceFromCamera = length(cameraPos - aPos);
    
    vec4 viewPos = view * vec4(aPos, 1.0);
    gl_Position = projection * viewPos;
    
    // Point size based on distance (closer = larger)
    float distanceFactor = max(0.1, 1.0 - DistanceFromCamera / 150.0);
    gl_PointSize = particleSize * distanceFactor;
}
