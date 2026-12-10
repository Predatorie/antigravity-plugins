#nullable enable

using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PixelArtTemplate.Core.Presentation;

namespace PixelArtTemplate.Fx;

/// <summary>
/// Two-pass deferred 2D normal-map lighting renderer powered by <c>Content/shaders/world_lit2d.mgfx</c>.
/// Pass 1 writes diffuse world geometry; Pass 2 writes paired tangent-space normals (<c>*_n.png</c>)
/// in one batch; Pass 3 composites both targets with directional key light, ambient fill, and up to
/// <see cref="WorldLightPool.MaxLights"/> dynamic point lights in one fullscreen draw call.
/// Falls back to unlit passthrough when the compiled shader is absent.
/// </summary>
public sealed class WorldLightingRenderer : IDisposable
{
    private const string ShaderRelativePath = "Content/shaders/world_lit2d.mgfx";
    private const string TechniqueNormalWrite = "NormalWrite";
    private const string TechniqueCompositeLit2D = "CompositeLit2D";

    private const string ParamNormalTexture = "NormalTexture";
    private const string ParamWorldSizePx = "WorldSizePx";
    private const string ParamCameraShakePx = "CameraShakePx";
    private const string ParamAmbientColor = "AmbientColor";
    private const string ParamKeyLightDir = "KeyLightDir";
    private const string ParamKeyLightColor = "KeyLightColor";
    private const string ParamNormalStrength = "NormalStrength";
    private const string ParamLightingEnabled = "LightingEnabled";
    private const string ParamLightPosRadius = "LightPosRadius";
    private const string ParamLightColorIntensity = "LightColorIntensity";

    private static readonly Color NeutralNormalClearColor = new(128, 128, 255, 255);
    private static readonly Color TransparentClearColor = new(0, 0, 0, 0);

    private static readonly Vector3 DefaultAmbientColor = new(0.32f, 0.29f, 0.37f);
    private static readonly Vector3 DefaultKeyLightDir = Vector3.Normalize(new Vector3(-0.44f, 0.48f, 0.76f));
    private static readonly Vector3 DefaultKeyLightColor = new(0.78f, 0.82f, 0.86f);
    private const float DefaultNormalStrength = 1.05f;

    private readonly WorldLightPool _lights = new();
    private readonly Vector4[] _lightPosRadius = new Vector4[WorldLightPool.MaxLights];
    private readonly Vector4[] _lightColorIntensity = new Vector4[WorldLightPool.MaxLights];
    private readonly List<Texture2D> _ownedNormalTextures = [];

    private Effect? _effect;
    private RenderTarget2D? _diffuseTarget;
    private RenderTarget2D? _normalTarget;
    private Texture2D? _flatNormalTexture;
    private int _widthPx;
    private int _heightPx;
    private bool _loadFailedLogged;

    public WorldLightPool Lights => _lights;

    public bool IsReady => _effect is not null && _diffuseTarget is not null && _normalTarget is not null;

    public Texture2D? FlatNormalTexture => _flatNormalTexture;

    public Vector3 AmbientColor { get; set; } = DefaultAmbientColor;
    public Vector3 KeyLightDir { get; set; } = DefaultKeyLightDir;
    public Vector3 KeyLightColor { get; set; } = DefaultKeyLightColor;

    public void LoadContent(GraphicsDevice gd, int worldWidthPx, int worldHeightPx)
    {
        _widthPx = worldWidthPx;
        _heightPx = worldHeightPx;

        _flatNormalTexture = new Texture2D(gd, 1, 1);
        _flatNormalTexture.SetData([NeutralNormalClearColor]);

        string fullPath = Path.Combine(AppContext.BaseDirectory, ShaderRelativePath);
        if (!File.Exists(fullPath))
        {
            LogLoadFailureOnce($"World lighting shader missing at {fullPath}; falling back to unlit world pass.");
            return;
        }

        try
        {
            byte[] bytecode = File.ReadAllBytes(fullPath);
            _effect = new Effect(gd, bytecode);
            _diffuseTarget = new RenderTarget2D(gd, worldWidthPx, worldHeightPx);
            _normalTarget = new RenderTarget2D(gd, worldWidthPx, worldHeightPx);
        }
        catch (Exception ex)
        {
            LogLoadFailureOnce($"Failed to initialize world lighting shader ({ex.Message}); falling back to unlit pass.");
            _effect?.Dispose();
            _effect = null;
            _diffuseTarget?.Dispose();
            _diffuseTarget = null;
            _normalTarget?.Dispose();
            _normalTarget = null;
        }
    }

    public Texture2D? LoadPairedNormalOrFlat(GraphicsDevice gd, string diffuseRelativePath)
    {
        string normalRelativePath = diffuseRelativePath.EndsWith(".png", StringComparison.OrdinalIgnoreCase)
            ? string.Concat(diffuseRelativePath.AsSpan(0, diffuseRelativePath.Length - 4), "_n.png")
            : diffuseRelativePath + "_n.png";

        string fullPath = Path.Combine(AppContext.BaseDirectory, normalRelativePath);
        if (!File.Exists(fullPath))
        {
            return _flatNormalTexture;
        }

        try
        {
            using FileStream fs = File.OpenRead(fullPath);
            Texture2D tex = Texture2D.FromStream(gd, fs);
            _ownedNormalTextures.Add(tex);
            return tex;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"[WorldLightingRenderer] Could not load normal map {normalRelativePath}: {ex.Message}");
            return _flatNormalTexture;
        }
    }

    public static Color NormalWriteColor(bool flipHorizontal, float strength = 1f)
    {
        byte r = flipHorizontal ? (byte)0 : (byte)255;
        byte g = (byte)Math.Clamp((int)MathF.Round(strength * 255f), 0, 255);
        return new Color(r, g, (byte)255, (byte)255);
    }

    public void BeginDiffusePass(GraphicsDevice gd, SpriteBatch spriteBatch)
    {
        if (!IsReady)
        {
            return;
        }

        spriteBatch.End();
        gd.SetRenderTarget(_diffuseTarget);
        gd.Clear(TransparentClearColor);
        spriteBatch.Begin(blendState: BlendState.NonPremultiplied, samplerState: SamplerState.PointClamp);
    }

    public void BeginNormalPass(GraphicsDevice gd, SpriteBatch spriteBatch)
    {
        if (!IsReady || _effect is null)
        {
            return;
        }

        spriteBatch.End();
        gd.SetRenderTarget(_normalTarget);
        gd.Clear(NeutralNormalClearColor);
        _effect.CurrentTechnique = _effect.Techniques[TechniqueNormalWrite];
        spriteBatch.Begin(
            sortMode: SpriteSortMode.Deferred,
            blendState: BlendState.NonPremultiplied,
            samplerState: SamplerState.PointClamp,
            depthStencilState: null,
            rasterizerState: null,
            effect: _effect);
    }

    public void CompositeToTarget(
        GraphicsDevice gd,
        RenderTarget2D? outputTarget,
        SpriteBatch spriteBatch,
        int shakeX,
        int shakeY,
        float normalStrength = DefaultNormalStrength,
        bool lightingEnabled = true)
    {
        if (!IsReady || _effect is null || _diffuseTarget is null || _normalTarget is null)
        {
            return;
        }

        spriteBatch.End();
        gd.SetRenderTarget(outputTarget);

        int activeCount = _lights.Count;
        for (int i = 0; i < WorldLightPool.MaxLights; i++)
        {
            if (i < activeCount)
            {
                WorldLight2D light = _lights.GetSlot(i);
                _lightPosRadius[i] = new Vector4(light.WorldXPx, light.WorldYPx, light.HeightZPx, light.RadiusPx);
                _lightColorIntensity[i] = new Vector4(light.ColorR, light.ColorG, light.ColorB, light.Intensity);
            }
            else
            {
                _lightPosRadius[i] = new Vector4(0f, 0f, WorldLightPool.MinValidHeightZPx, WorldLightPool.MinValidRadiusPx);
                _lightColorIntensity[i] = Vector4.Zero;
            }
        }

        _effect.CurrentTechnique = _effect.Techniques[TechniqueCompositeLit2D];
        _effect.Parameters[ParamNormalTexture]?.SetValue(_normalTarget);
        _effect.Parameters[ParamWorldSizePx]?.SetValue(new Vector2(_widthPx, _heightPx));
        _effect.Parameters[ParamCameraShakePx]?.SetValue(new Vector2(shakeX, shakeY));
        _effect.Parameters[ParamAmbientColor]?.SetValue(AmbientColor);
        _effect.Parameters[ParamKeyLightDir]?.SetValue(KeyLightDir);
        _effect.Parameters[ParamKeyLightColor]?.SetValue(KeyLightColor);
        _effect.Parameters[ParamNormalStrength]?.SetValue(normalStrength);
        _effect.Parameters[ParamLightingEnabled]?.SetValue(lightingEnabled ? 1f : 0f);
        _effect.Parameters[ParamLightPosRadius]?.SetValue(_lightPosRadius);
        _effect.Parameters[ParamLightColorIntensity]?.SetValue(_lightColorIntensity);

        spriteBatch.Begin(
            sortMode: SpriteSortMode.Immediate,
            blendState: BlendState.Opaque,
            samplerState: SamplerState.PointClamp,
            depthStencilState: null,
            rasterizerState: null,
            effect: _effect);
        spriteBatch.Draw(_diffuseTarget, new Rectangle(0, 0, _widthPx, _heightPx), Color.White);
        spriteBatch.End();

        spriteBatch.Begin(blendState: BlendState.NonPremultiplied, samplerState: SamplerState.PointClamp);
    }

    public void Dispose()
    {
        for (int i = 0; i < _ownedNormalTextures.Count; i++)
        {
            _ownedNormalTextures[i].Dispose();
        }
        _ownedNormalTextures.Clear();

        _normalTarget?.Dispose();
        _normalTarget = null;
        _diffuseTarget?.Dispose();
        _diffuseTarget = null;
        _flatNormalTexture?.Dispose();
        _flatNormalTexture = null;
        _effect?.Dispose();
        _effect = null;
    }

    private void LogLoadFailureOnce(string message)
    {
        if (_loadFailedLogged)
        {
            return;
        }

        _loadFailedLogged = true;
        Console.Error.WriteLine($"[WorldLightingRenderer] {message}");
    }
}
