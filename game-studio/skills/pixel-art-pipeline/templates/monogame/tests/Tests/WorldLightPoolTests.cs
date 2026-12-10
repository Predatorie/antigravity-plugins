#nullable enable

using PixelArtTemplate.Core.Presentation;
using Xunit;

namespace PixelArtTemplate.Tests;

public sealed class WorldLightPoolTests
{
    [Fact]
    public void TryAdd_RejectsZeroIntensityOrTooSmallRadius()
    {
        var pool = new WorldLightPool();

        Assert.False(pool.TryAdd(100f, 100f, 32f, 0.5f, 1f, 0.8f, 0.4f, 1f));
        Assert.False(pool.TryAdd(100f, 100f, 32f, 120f, 1f, 0.8f, 0.4f, 0f));
        Assert.Equal(0, pool.Count);
    }

    [Fact]
    public void TryAdd_WhenFull_EvictsLowestPriorityLight()
    {
        var pool = new WorldLightPool();
        for (int i = 0; i < WorldLightPool.MaxLights; i++)
        {
            int priority = i == 5 ? WorldLightPool.PriorityPractical - 5 : WorldLightPool.PriorityPractical;
            Assert.True(pool.TryAdd(i * 10f, 200f, 24f, 140f, 1f, 0.7f, 0.3f, 0.6f, priority));
        }

        bool replaced = pool.TryAdd(
            640f,
            360f,
            48f,
            260f,
            1f,
            0.9f,
            0.4f,
            1.4f,
            WorldLightPool.PriorityCombatBurst);

        Assert.True(replaced);
        Assert.Equal(WorldLightPool.MaxLights, pool.Count);
        WorldLight2D slot5 = pool.GetSlot(5);
        Assert.Equal(640f, slot5.WorldXPx);
        Assert.Equal(WorldLightPool.PriorityCombatBurst, slot5.Priority);
    }

    [Fact]
    public void Clear_ZeroesActiveCountAndUnusedSlots()
    {
        var pool = new WorldLightPool();
        pool.TryAdd(200f, 300f, 40f, 180f, 1f, 0.8f, 0.5f, 0.9f);
        pool.Clear();

        Assert.Equal(0, pool.Count);
        Assert.Equal(0f, pool.GetSlot(0).Intensity);
    }

    [Fact]
    public void ComputeQuadraticAttenuation_MatchesBoundsAndHalfwayFalloff()
    {
        Assert.Equal(1f, WorldLightPool.ComputeQuadraticAttenuation(0f, 200f), precision: 4);
        Assert.Equal(0.25f, WorldLightPool.ComputeQuadraticAttenuation(100f, 200f), precision: 4);
        Assert.Equal(0f, WorldLightPool.ComputeQuadraticAttenuation(200f, 200f), precision: 4);
    }

    [Fact]
    public void FlipNormalXChannel_InvertsAroundHalfAndIsInvolution()
    {
        Assert.Equal(0.8f, WorldLightPool.FlipNormalXChannel(0.8f, flipHorizontal: false), precision: 5);
        float flipped = WorldLightPool.FlipNormalXChannel(0.8f, flipHorizontal: true);
        Assert.Equal(0.2f, flipped, precision: 5);
        Assert.Equal(0.8f, WorldLightPool.FlipNormalXChannel(flipped, flipHorizontal: true), precision: 5);
    }
}
