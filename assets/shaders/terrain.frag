#version 330 core

// Terrain fragment shader with multi-texture blending and atmospheric effects

in vec3 FragPos;
in vec3 Normal;
in vec3 Color;
in vec2 TexCoord;

out vec4 FragColor;

uniform vec3 lightDir;
uniform vec3 lightColor;
uniform vec3 viewPos;
uniform float ambientStrength;

// Weather/Atmospheric uniforms
uniform float fogDensity;
uniform vec3 fogColor;
uniform float cloudCoverage;  // 0.0 to 1.0
uniform float timeOfDay;      // 0.0 to 1.0 (0=midnight, 0.5=noon)

// Texture uniforms
uniform sampler2D texGrass;
uniform sampler2D texRock;
uniform sampler2D texSnow;
uniform sampler2D texRhyolite;
uniform sampler2D texSulfur;
uniform bool useTextures;
uniform bool useSatelliteTexture;

// Triplanar texture mapping function
vec3 triplanarMap(sampler2D tex, vec3 worldPos, vec3 worldNorm) {
    // Calculate blend weights based on normal
    vec3 blendWeights = abs(worldNorm);
    blendWeights = blendWeights / (blendWeights.x + blendWeights.y + blendWeights.z);
    
    // Sample texture from 3 planes
    float scale = 0.05; // Texture tiling scale
    vec3 xProj = texture(tex, worldPos.yz * scale).rgb;
    vec3 yProj = texture(tex, worldPos.xz * scale).rgb;
    vec3 zProj = texture(tex, worldPos.xy * scale).rgb;
    
    // Blend based on normal direction
    return xProj * blendWeights.x + yProj * blendWeights.y + zProj * blendWeights.z;
}

// Height-based texture blending
vec3 getTexturedColor(vec3 worldPos, vec3 worldNorm, float heightRatio) {
    // Calculate slope (0 = flat, 1 = vertical)
    float slope = 1.0 - worldNorm.y;
    
    // Base texture selection based on height
    vec3 texColor;
    
    if (heightRatio < 0.2) {
        // Low areas - grass/moss
        texColor = triplanarMap(texGrass, worldPos, worldNorm);
    }
    else if (heightRatio < 0.45) {
        // Lower slopes - rhyolite (rust-colored)
        vec3 rhyolite = triplanarMap(texRhyolite, worldPos, worldNorm);
        
        // Blend with grass on gentle slopes
        if (slope < 0.3) {
            vec3 grass = triplanarMap(texGrass, worldPos, worldNorm);
            float blendFactor = slope / 0.3;
            texColor = mix(grass, rhyolite, blendFactor);
        } else {
            texColor = rhyolite;
        }
    }
    else if (heightRatio < 0.65) {
        // Mid slopes - sulfur deposits and rock
        vec3 sulfur = triplanarMap(texSulfur, worldPos, worldNorm);
        vec3 rock = triplanarMap(texRock, worldPos, worldNorm);
        
        // Blend based on position (creates mineral bands)
        float bandNoise = sin(worldPos.x * 0.1) * cos(worldPos.z * 0.1);
        float bandFactor = (bandNoise + 1.0) * 0.5;
        texColor = mix(sulfur, rock, bandFactor);
    }
    else {
        // Upper slopes and peaks - rock transitioning to snow
        vec3 rock = triplanarMap(texRock, worldPos, worldNorm);
        vec3 snow = triplanarMap(texSnow, worldPos, worldNorm);
        
        // Snow accumulates on flat surfaces
        float snowFactor = heightRatio - 0.65;
        snowFactor *= (1.0 - slope * 0.5); // Less snow on steep slopes
        snowFactor = clamp(snowFactor * 3.0, 0.0, 1.0);
        
        texColor = mix(rock, snow, snowFactor);
    }
    
    return texColor;
}

void main()
{
    // Normalize inputs
    vec3 norm = normalize(Normal);
    vec3 lightDirection = normalize(-lightDir);
    
    // Calculate height ratio for texture selection
    float heightRatio = (FragPos.y + 50.0) / 150.0; // Adjust based on your terrain scale
    heightRatio = clamp(heightRatio, 0.0, 1.0);
    
    // Get base color (either textured or vertex color)
    vec3 baseColor;
    if (useTextures && !useSatelliteTexture) {
        // Use procedural multi-texture blending
        baseColor = getTexturedColor(FragPos, norm, heightRatio);
    } else {
        // Use vertex colors (satellite texture or procedural colors)
        baseColor = Color;
    }
    
    // Weather-adjusted lighting (clouds reduce light intensity)
    float weatherDimming = 1.0 - (cloudCoverage * 0.4);
    
    // Time-of-day ambient lighting (darker at night, brighter at noon)
    float timeAmbient = 0.3 + (sin(timeOfDay * 3.14159) * 0.5);
    vec3 ambient = ambientStrength * lightColor * weatherDimming * timeAmbient;
    
    // Enhanced diffuse lighting with wrap-around for softer shadows
    float diffWrap = max(dot(norm, lightDirection), 0.0);
    float diffWrapped = (diffWrap + 0.3) / 1.3;  // Wrap lighting
    vec3 diffuse = diffWrapped * lightColor * weatherDimming;
    
    // Subtle specular on wet/mineral surfaces
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 halfwayDir = normalize(lightDirection + viewDir);
    float spec = pow(max(dot(norm, halfwayDir), 0.0), 16.0);
    
    // Vary specularity based on color (blue areas are wetter/shinier)
    float specularity = baseColor.b * 0.3 + 0.1;
    vec3 specular = specularity * spec * lightColor * weatherDimming;
    
    // Enhanced color with subtle ambient occlusion (darker in valleys)
    float ao = 0.85 + (norm.y * 0.15);  // Downward-facing surfaces are darker
    baseColor = baseColor * ao;
    
    // Combine lighting
    vec3 result = (ambient + diffuse + specular) * baseColor;
    
    // Add subtle color grading to match atmospheric quality
    vec3 shadowTint = vec3(0.85, 0.90, 1.0);
    vec3 highlightTint = vec3(1.05, 1.0, 0.95);
    float luminance = dot(result, vec3(0.299, 0.587, 0.114));
    vec3 tint = mix(shadowTint, highlightTint, luminance);
    result *= tint;
    
    // Exponential distance fog with height-based density
    float distanceFromCamera = length(viewPos - FragPos);
    float heightFactor = 1.0 + max(0.0, (FragPos.y - viewPos.y) * 0.001);
    float fogFactor = 1.0 - exp(-fogDensity * distanceFromCamera * heightFactor);
    fogFactor = clamp(fogFactor, 0.0, 1.0);
    
    // Mix terrain color with atmospheric fog
    result = mix(result, fogColor, fogFactor);
    
    FragColor = vec4(result, 1.0);
}
