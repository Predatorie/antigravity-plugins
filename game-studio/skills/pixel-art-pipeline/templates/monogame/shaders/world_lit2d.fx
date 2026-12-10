#if OPENGL
    #define PS_SHADERMODEL ps_3_0
#else
    #define PS_SHADERMODEL ps_4_0_level_9_1
#endif

// Deferred 2D normal-mapped lighting shader for MonoGame DesktopGL.
// Convention: OpenGL tangent-space normal maps (+R = right, +G = up, +B = viewer).
// Pass 1 (NormalWrite): renders *_n.png normal strips into the 1280x720 normal buffer,
//   inverting R when vertex Color.r < 0.5 (horizontally flipped sprites).
// Pass 2 (CompositeLit2D): composites diffuse world + normal buffer + key/ambient + 16 dynamic 2D lights.

Texture2D SpriteTexture;
sampler2D SpriteTextureSampler = sampler_state
{
    Texture = <SpriteTexture>;
    MinFilter = Point;
    MagFilter = Point;
    AddressU = Clamp;
    AddressV = Clamp;
};

Texture2D NormalTexture;
sampler2D NormalTextureSampler = sampler_state
{
    Texture = <NormalTexture>;
    MinFilter = Point;
    MagFilter = Point;
    AddressU = Clamp;
    AddressV = Clamp;
};

float2 WorldSizePx;
float2 CameraShakePx;
float3 AmbientColor;
float3 KeyLightDir;
float3 KeyLightColor;
float NormalStrength;
float LightingEnabled;

// Fixed 16-light pool (zero per-frame allocations; unused slots carry intensity = 0 in ColorIntensity.a).
// PosRadius: x = worldX (px), y = worldY (px), z = heightZ (px), w = radius (px)
// ColorIntensity: rgb = linear-like tint, a = intensity multiplier
float4 LightPosRadius[16];
float4 LightColorIntensity[16];

struct VertexShaderOutput
{
    float4 Position : SV_POSITION;
    float4 Color : COLOR0;
    float2 TextureCoordinates : TEXCOORD0;
};

float4 NormalWritePS(VertexShaderOutput input) : COLOR0
{
    float4 n = tex2D(SpriteTextureSampler, input.TextureCoordinates);
    clip(n.a - 0.5);

    // Encode horizontal sprite flip in vertex Color.r: < 0.5 flips tangent X.
    float flipX = step(input.Color.r, 0.5);
    float nx = lerp(n.r, 1.0 - n.r, flipX);
    // Color.g carries per-sprite normal strength blend (1.0 = full relief, 0.0 = flat neutral)
    float strength = input.Color.g;
    float3 outN = lerp(float3(0.5, 0.5, 1.0), float3(nx, n.g, n.b), strength);
    return float4(outN, 1.0);
}

float4 CompositeLit2DPS(VertexShaderOutput input) : COLOR0
{
    float4 diffuse = tex2D(SpriteTextureSampler, input.TextureCoordinates) * input.Color;
    if (LightingEnabled < 0.5 || diffuse.a < 0.01)
    {
        return diffuse;
    }

    float3 nSample = tex2D(NormalTextureSampler, input.TextureCoordinates).rgb;
    float3 rawN = (nSample * 2.0) - 1.0;
    rawN.xy *= NormalStrength;
    rawN.z = max(rawN.z, 0.12);
    float3 normal = normalize(rawN);

    // Base directional key light (top-left 45 deg overcast British daylight) + cool slate-plum ambient
    float keyNdotL = saturate(dot(normal, normalize(KeyLightDir)));
    // Soft half-Lambert wrap prevents harsh black faces while keeping clear bevel relief
    float keyWrap = (keyNdotL * 0.72) + 0.28;
    float3 totalLight = AmbientColor + (KeyLightColor * keyWrap);

    float2 worldPos = (input.TextureCoordinates * WorldSizePx) - CameraShakePx;

    // 16 dynamic 2D point/spot lights (footlights, limelight, torch, Beat-3 aura, explosions)
    for (int i = 0; i < 16; i++)
    {
        float intensity = LightColorIntensity[i].a;
        float radius = max(LightPosRadius[i].w, 1.0);
        float2 deltaScreen = LightPosRadius[i].xy - worldPos;
        float dist2D = length(deltaScreen);

        // Smooth quadratic distance falloff reaching 0 cleanly at radius
        float atten = saturate(1.0 - (dist2D / radius));
        atten = atten * atten;

        // Convert screen-space delta (+Y down) into normal-map space (+Y up)
        float3 toLight = normalize(float3(deltaScreen.x, -deltaScreen.y, max(LightPosRadius[i].z, 8.0)));
        float ndotl = saturate(dot(normal, toLight));
        float lambert = (ndotl * 0.78) + 0.22;

        // Subtle crisp rim/specular glint on beveled brass, steel, and wet stone
        float3 halfVec = normalize(toLight + float3(0.0, 0.0, 1.0));
        float spec = pow(saturate(dot(normal, halfVec)), 18.0) * 0.16;

        totalLight += LightColorIntensity[i].rgb * (intensity * atten * (lambert + spec));
    }

    // Gentle highlight shoulder keeps bright clown greasepaint crisp without clipping to flat white
    float3 litRgb = diffuse.rgb * totalLight;
    litRgb = litRgb / (1.0 + max(litRgb - 0.92, 0.0) * 0.35);
    return float4(saturate(litRgb), diffuse.a);
}

technique NormalWrite
{
    pass P0
    {
        PixelShader = compile PS_SHADERMODEL NormalWritePS();
    }
}

technique CompositeLit2D
{
    pass P0
    {
        PixelShader = compile PS_SHADERMODEL CompositeLit2DPS();
    }
}
