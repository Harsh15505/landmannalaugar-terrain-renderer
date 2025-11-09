#version 330 core

// Water vertex shader with animated waves

layout(location = 0) in vec3 aPos;
layout(location = 1) in vec2 aTexCoord;

out vec3 FragPos;
out vec2 TexCoord;
out vec3 Normal;
out vec4 ClipSpace;

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;
uniform float time;
uniform float waveHeight;

void main()
{
    // Animated wave displacement
    float wave1 = sin(aPos.x * 0.5 + time * 0.3) * cos(aPos.z * 0.3 + time * 0.2);
    float wave2 = sin(aPos.x * 0.3 - time * 0.4) * cos(aPos.z * 0.5 - time * 0.3);
    float displacement = (wave1 + wave2) * waveHeight;
    
    vec3 pos = aPos;
    pos.y += displacement;
    
    FragPos = vec3(model * vec4(pos, 1.0));
    TexCoord = aTexCoord;
    
    // Calculate approximate normal for lighting (wave normal)
    vec3 tangent = vec3(1.0, cos(aPos.x * 0.5 + time * 0.3) * waveHeight * 0.5, 0.0);
    vec3 bitangent = vec3(0.0, cos(aPos.z * 0.3 + time * 0.2) * waveHeight * 0.3, 1.0);
    Normal = normalize(cross(tangent, bitangent));
    
    ClipSpace = projection * view * vec4(FragPos, 1.0);
    gl_Position = ClipSpace;
}
