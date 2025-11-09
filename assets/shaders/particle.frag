#version 330 core

// Particle fragment shader
in vec3 ParticlePos;
in float DistanceFromCamera;

out vec4 FragColor;

uniform vec3 particleColor;
uniform float particleAlpha;
uniform bool isRain;
uniform vec3 fogColor;

void main()
{
    // Calculate circular shape for particles
    vec2 coord = gl_PointCoord - vec2(0.5);
    float dist = length(coord);
    
    if (isRain) {
        // Rain: vertical streaks
        if (dist > 0.3 || coord.y < -0.3) {
            discard;
        }
        // Elongate in Y direction for streak effect
        float streak = smoothstep(0.3, 0.0, abs(coord.x)) * smoothstep(0.5, -0.3, coord.y);
        
        // Rain is more visible (brighter white-blue)
        vec3 rainColor = mix(particleColor, vec3(0.9, 0.95, 1.0), 0.5);
        float alpha = particleAlpha * streak * 0.6;
        FragColor = vec4(rainColor, alpha);
    }
    else {
        // Snow: soft circular particles
        if (dist > 0.5) {
            discard;
        }
        float softness = smoothstep(0.5, 0.0, dist);
        
        // Snow is pure white
        vec3 snowColor = vec3(1.0, 1.0, 1.0);
        float alpha = particleAlpha * softness * 0.8;
        FragColor = vec4(snowColor, alpha);
    }
    
    // Fade out with distance (blend into fog)
    float distanceFade = smoothstep(150.0, 50.0, DistanceFromCamera);
    FragColor.a *= distanceFade;
    
    // Blend towards fog color at distance
    FragColor.rgb = mix(fogColor, FragColor.rgb, distanceFade);
}
