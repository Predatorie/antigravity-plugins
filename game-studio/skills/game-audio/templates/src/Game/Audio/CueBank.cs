#nullable enable

using Microsoft.Xna.Framework.Audio;

namespace GameAudioTemplate;

/// <summary>
/// The game's recorded sound effects, loaded from the <see cref="AudioPack"/> at startup and
/// played by name. Each cue is sounds/&lt;name&gt;.wav in the pack, so "hit" or "boss/roar".
///
/// Every cue is built on the update thread, as every OpenAL call must be (rule 6). A cue that
/// will not parse is a content error and stops the game at load, like any other bad content file;
/// a machine with no audio device plays on in silence with one line on stderr (rule 11).
/// </summary>
internal sealed class CueBank : IDisposable
{
    public const string Folder = "sounds";
    public const string Extension = ".wav";

    private readonly Dictionary<string, SoundEffect> _cues = new(StringComparer.Ordinal);

    /// <param name="audio">The build's audio pack. Null leaves the bank silent.</param>
    public CueBank(AudioPack? audio)
    {
        if (audio is null)
        {
            return;
        }

        var prefix = Folder + "/";
        var clips = audio.Names
            .Where(entry => entry.StartsWith(prefix, StringComparison.Ordinal) && entry.EndsWith(Extension, StringComparison.Ordinal))
            .Select(entry => (Name: entry[prefix.Length..^Extension.Length], Clip: WavFile.Read(audio, entry)))
            .ToList();
        try
        {
            foreach (var (name, clip) in clips)
            {
                var channels = clip.Channels == 1 ? AudioChannels.Mono : AudioChannels.Stereo;
                _cues[name] = new SoundEffect(clip.Pcm, clip.SampleRate, channels);
            }

            IsAvailable = true;
        }
        catch (Exception ex) when (AudioDevice.IsMissing(ex))
        {
            Release();
            Console.Error.WriteLine($"Sound is off for this session: {ex.Message}");
        }
    }

    public bool IsAvailable { get; private set; }

    /// <summary>0 to 1, the player's sound setting, applied to every cue.</summary>
    public float Volume { get; set; } = 1f;

    public IReadOnlyCollection<string> Names => _cues.Keys;

    /// <summary>
    /// Plays a cue once. False when sound is off or every OpenAL source MonoGame allows is busy, so
    /// a burst of cues drops the overflow instead of throwing. A name the pack does not hold is a
    /// bug in the caller and throws.
    /// </summary>
    public bool Play(string name, float volume = 1f, float pitch = 0f, float pan = 0f)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        if (!IsAvailable)
        {
            return false;
        }

        if (!_cues.TryGetValue(name, out var effect))
        {
            throw new ArgumentException($"No cue named '{name}' is in the audio pack.", nameof(name));
        }

        try
        {
            return effect.Play(Math.Clamp(Volume * volume, 0f, 1f), pitch, pan);
        }
        catch (Exception ex) when (AudioDevice.IsMissing(ex))
        {
            Release();
            Console.Error.WriteLine($"Sound is off for this session: {ex.Message}");
            return false;
        }
    }

    public void Dispose() => Release();

    /// <summary>The OpenAL controller may already be gone at shutdown; losing the handles is all that costs.</summary>
    private void Release()
    {
        IsAvailable = false;
        foreach (var effect in _cues.Values)
        {
            try
            {
                effect.Dispose();
            }
            catch (Exception ex) when (AudioDevice.IsMissing(ex) || ex is InvalidOperationException)
            {
                // Nothing left to release.
            }
        }

        _cues.Clear();
    }
}
