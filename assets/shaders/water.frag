#version 330 core

// Enhanced water fragment shader with dynamic waves and reflections

in vec3 FragPos;
in vec2 TexCoord;
in vec3 Normal;
in vec4 ClipSpace;

out vec4 FragColor;

uniform vec3 viewPos;
uniform vec3 lightDir;
uniform vec3 lightColor;
uniform vec3 skyColor;
uniform vec3 waterColor;
uniform float time;
uniform float waterAlpha;
uniform float waveStrength;

// Improved wave normal calculation
vec3 calculateWaveNormal(vec2 pos, float time) {
    // Multiple wave frequencies for realistic water
    float wave1 = sin(pos.x * 0.1 + time * 0.5) * cos(pos.y * 0.1 + time * 0.3);
    float wave2 = sin(pos.x * 0.2 - time * 0.7) * sin(pos.y * 0.15 + time * 0.4);
    float wave3 = cos(pos.x * 0.15 + time * 0.6) * sin(pos.y * 0.2 - time * 0.5);
    
    // Combine waves
    float height = (wave1 + wave2 * 0.5 + wave3 * 0.3) * waveStrength;
    
    // Calculate tangent and bitangent for normal
    float offset = 0.1;
    float heightX = sin((pos.x + offset) * 0.1 + time * 0.5) * cos(pos.y * 0.1 + time * 0.3) * waveStrength;
    float heightZ = sin(pos.x * 0.1 + time * 0.5) * cos((pos.y + offset) * 0.1 + time * 0.3) * waveStrength;
    
    vec3 tangent = normalize(vec3(offset, heightX - height, 0.0));
    vec3 bitangent = normalize(vec3(0.0, heightZ - height, offset));
    
    return normalize(cross(tangent, bitangent));
}

void main()
{
    // Calculate dynamic wave normal
    vec3 waveNorm = calculateWaveNormal(FragPos.xz, time);
    vec3 norm = normalize(mix(Normal, waveNorm, 0.6)); // Blend with base normal
    
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 lightDirection = normalize(-lightDir);
    
    // Water base color (glacial blue-green)
    vec3 baseWaterColor = waterColor;
    
    // Enhanced Fresnel effect (more reflective at grazing angles)
    float fresnel = pow(1.0 - max(dot(viewDir, norm), 0.0), 3.0);
    fresnel = clamp(fresnel, 0.2, 1.0);
    
    // Enhanced reflection (blend with sky color based on fresnel)
    vec3 reflection = skyColor * fresnel;
    
    // Add subtle foam at wave peaks
    float foamFactor = max(0.0, waveNorm.y - 0.95) * 10.0;
    vec3 foam = vec3(1.0) * foamFactor;
    
    // Diffuse lighting
    float diff = max(dot(norm, lightDirection), 0.0);
    vec3 diffuse = diff * lightColor * 0.5;
    
    // Enhanced specular highlights (sun reflection on water)
    vec3 halfwayDir = normalize(lightDirection + viewDir);
    float spec = pow(max(dot(norm, halfwayDir), 0.0), 256.0);
    vec3 specular = spec * lightColor;
    
    // Ambient lighting
    vec3 ambient = lightColor * 0.3;
    
    // Combine water color with reflections
    vec3 waterResult = baseWaterColor * (ambient + diffuse);
    vec3 finalColor = mix(waterResult, reflection, fresnel * 0.8);
    finalColor += specular;
    finalColor += foam; // Add foam
    
    // Add subtle depth darkening and color shift
    float depth = clamp(FragPos.y * 0.01, 0.0, 0.5);
    finalColor *= (1.0 - depth);
    
    // Add subtle caustic-like effect (moving light patterns)
    float caustic = sin(FragPos.x * 0.5 + time * 2.0) * cos(FragPos.z * 0.5 - time * 1.5);
    caustic = max(0.0, caustic) * 0.1;
    finalColor += caustic * lightColor;
    
    // Output with transparency
    FragColor = vec4(finalColor, waterAlpha);
}
