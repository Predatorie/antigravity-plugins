#nullable enable

namespace PixelArtTemplate.Core.Presentation;

/// <summary>
/// One dynamic 2D point light in virtual world pixel coordinates.
/// </summary>
public struct WorldLight2D
{
    public float WorldXPx;
    public float WorldYPx;
    public float HeightZPx;
    public float RadiusPx;
    public float ColorR;
    public float ColorG;
    public float ColorB;
    public float Intensity;
    public int Priority;
}

/// <summary>
/// Fixed-capacity, zero-allocation 2D light pool feeding <c>shaders/world_lit2d.fx</c>.
/// When all <see cref="MaxLights"/> slots are occupied, higher-priority lights replace
/// lower-priority lights.
/// </summary>
public sealed class WorldLightPool
{
    public const int MaxLights = 16;
    public const float MinValidRadiusPx = 1f;
    public const float MinValidHeightZPx = 8f;
    public const float MinActiveIntensity = 0.001f;

    public const int PriorityPractical = 10;
    public const int PriorityPickup = 20;
    public const int PriorityPlayerAura = 40;
    public const int PriorityCombatBurst = 60;

    private readonly WorldLight2D[] _lights = new WorldLight2D[MaxLights];
    private int _count;

    public int Count => _count;

    public ReadOnlySpan<WorldLight2D> ActiveLights => _lights.AsSpan(0, _count);

    public void Clear()
    {
        for (int i = 0; i < _count; i++)
        {
            _lights[i] = default;
        }

        _count = 0;
    }

    public bool TryAdd(
        float worldXPx,
        float worldYPx,
        float heightZPx,
        float radiusPx,
        float colorR,
        float colorG,
        float colorB,
        float intensity,
        int priority = PriorityPractical)
    {
        if (radiusPx < MinValidRadiusPx || intensity < MinActiveIntensity)
        {
            return false;
        }

        var light = new WorldLight2D
        {
            WorldXPx = worldXPx,
            WorldYPx = worldYPx,
            HeightZPx = MathF.Max(heightZPx, MinValidHeightZPx),
            RadiusPx = radiusPx,
            ColorR = Math.Clamp(colorR, 0f, 2f),
            ColorG = Math.Clamp(colorG, 0f, 2f),
            ColorB = Math.Clamp(colorB, 0f, 2f),
            Intensity = MathF.Max(0f, intensity),
            Priority = priority
        };

        if (_count < MaxLights)
        {
            _lights[_count++] = light;
            return true;
        }

        int victimIdx = -1;
        int lowestPriority = priority;
        float lowestIntensity = intensity;
        for (int i = 0; i < MaxLights; i++)
        {
            int p = _lights[i].Priority;
            float inten = _lights[i].Intensity;
            if (p < lowestPriority || (p == lowestPriority && inten < lowestIntensity))
            {
                lowestPriority = p;
                lowestIntensity = inten;
                victimIdx = i;
            }
        }

        if (victimIdx < 0)
        {
            return false;
        }

        _lights[victimIdx] = light;
        return true;
    }

    public WorldLight2D GetSlot(int index)
    {
        if ((uint)index >= (uint)_count)
        {
            return default;
        }

        return _lights[index];
    }

    public static float ComputeQuadraticAttenuation(float distancePx, float radiusPx)
    {
        if (radiusPx < MinValidRadiusPx || distancePx >= radiusPx)
        {
            return 0f;
        }

        float clampedDist = MathF.Max(0f, distancePx);
        float linear = 1f - (clampedDist / radiusPx);
        return linear * linear;
    }

    public static float FlipNormalXChannel(float normalR01, bool flipHorizontal)
    {
        float clamped = Math.Clamp(normalR01, 0f, 1f);
        return flipHorizontal ? (1f - clamped) : clamped;
    }
}
