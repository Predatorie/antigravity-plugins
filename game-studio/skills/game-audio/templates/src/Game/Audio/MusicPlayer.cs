#nullable enable

using Microsoft.Xna.Framework.Audio;

namespace GameAudioTemplate;

/// <summary>
/// Plays the soundtrack. Each track is read from the <see cref="AudioPack"/>, decoded to PCM on a
/// worker thread by <see cref="OggDecoder"/>, and played as one looping <see cref="SoundEffect"/>
/// built on the update thread.
///
/// It does not use MonoGame's <c>MediaPlayer</c>. On DesktopGL that streams the Ogg from a file
/// path on a lowest-priority thread that polls ten times a second, reopens the file at every loop
/// and drops the buffers it filled at that moment. A sibling game on the same path heard its music
/// replay its first seconds at track changes on Linux, and a looping <c>SoundEffect</c> is what
/// cured it there; dotnet-game-audio.md records how much of this path has been checked on each
/// platform. A looping buffer adds no gap of its own, because OpenAL wraps it sample for sample,
/// so a click still heard at a loop is in the decode's frame count or in the file's loop point.
/// The cost is memory, about 10.6 MB per stereo minute at 44.1 kHz, and twice that while the
/// next track decodes under the last (rule 9).
///
/// The rule the threading follows: the worker only reads bytes and decodes them; every OpenAL call,
/// building the sound included, is made here, on the update thread. Which track is coming next is
/// <see cref="MusicDirector"/>'s alone (<see cref="MusicDirector.Upcoming"/>); this class only
/// keeps what the host holds, the sound and the one track whose PCM it is waiting for.
///
/// <see cref="MusicDirector"/> decides what should be sounding and how loud; this class is only
/// the part that needs the host. If the machine has no audio device it stays silent and the game
/// runs on.
/// </summary>
internal sealed class MusicPlayer : IDisposable
{
    public const string Folder = "music";
    public const string Extension = ".ogg";

    /// <summary>
    /// The largest track the player will index, well past a long track at -q 6 (about 2 MB a minute). It
    /// bounds what a replaced pack can hand the decoder; <see cref="OggDecoder.MaxPcmBytes"/> bounds
    /// what the decode allocates.
    /// </summary>
    public const long MaxTrackBytes = 32L * 1024 * 1024;

    private readonly AudioPack? _audio;
    private readonly MusicDirector _director = new();
    private readonly TrackPrefetch _prefetch;
    private MusicPicker _picker = new(runSeed: 0);
    private (string Track, string File)? _starting;
    private SoundEffect? _effect;
    private SoundEffectInstance? _instance;
    private string? _instanceTrack;
    private bool _playRefused;
    private double _gain = 1;
    private bool _disposed;

    /// <param name="audio">The build's audio pack. Null leaves the player silent.</param>
    /// <param name="fixedStep">
    /// True while the game records footage on a fixed frame step: the decode then runs on the
    /// update thread rather than a worker, because a track that started on whichever frame a
    /// worker happened to finish would start on a different frame in every take of the same seed.
    /// </param>
    public MusicPlayer(AudioPack? audio, bool fixedStep = false)
    {
        _prefetch = fixedStep
            ? new TrackPrefetch((file, cancel) => DecodeNow(file, cancel))
            : new TrackPrefetch((file, cancel) => Task.Run(() => Decode(file, cancel), cancel));
        if (audio is null)
        {
            return;
        }

        foreach (var file in MusicCatalog.AllFiles)
        {
            var entry = EntryOf(file);
            if (!audio.Contains(entry))
            {
                throw new AudioContentException($"Music file '{file}' is not in the audio pack.");
            }

            if (audio.LengthOf(entry) > MaxTrackBytes)
            {
                throw new AudioContentException($"Music file '{file}' in the audio pack is larger than {MaxTrackBytes} bytes.");
            }
        }

        // Only the names are checked here. A track is read and decoded when it is first wanted.
        _audio = audio;
        IsAvailable = true;
    }

    public bool IsAvailable { get; private set; }

    /// <summary>0 to 1, the player's music setting. Separate from the sound bank's so the score can sit under the cues.</summary>
    public double Gain
    {
        get => _gain;
        set
        {
            _gain = Math.Clamp(value, 0, 1);
            ApplyVolume();
        }
    }

    public string? Current => _director.Current;

    /// <summary>
    /// True once a track that plays once (<see cref="MusicCatalog.Repeats"/> false) has played to
    /// its end, so the game can start the next one. A looping track never finishes. It turns
    /// false as soon as a track is asked for, so one ended track gives one next request, and asking
    /// for the ended track plays it again. <see cref="Update"/> sets it, so reading it never touches
    /// OpenAL.
    /// </summary>
    public bool Finished => !_disposed && IsAvailable && _director.Finished;

    /// <summary>Fades the music to nothing and back without changing the track or its place.</summary>
    public bool Silenced
    {
        get => _director.Silenced;
        set => _director.Silenced = value;
    }

    /// <summary>Ties which recording each start picks to the run seed. Called once the run seed is known.</summary>
    public void SeedPicks(int runSeed) => _picker = new MusicPicker(runSeed);

    public static string EntryOf(string file) => AudioPack.EntryName(Folder, file, Extension);

    /// <summary>
    /// Asks for a track by name. Safe to call every frame, and asking for the one already playing
    /// does nothing, which is what keeps a track unbroken across the screens that share it. Once
    /// <see cref="Finished"/>, asking for the same track plays it again. Asking for nothing stops the music and lets its buffer go.
    /// A name the catalog does not hold is a bug in the caller and throws, sound or no sound.
    /// </summary>
    public void Request(string? track)
    {
        if (track is not null)
        {
            MusicCatalog.FilesOf(track);
        }

        if (_disposed || !IsAvailable)
        {
            return;
        }

        _director.Request(track);
        if (track is null)
        {
            ReleaseSound();
            _starting = null;
            _prefetch.Forget();
        }
    }

    public void Update(TimeSpan delta)
    {
        if (_disposed || !IsAvailable)
        {
            return;
        }

        try
        {
            // The next track decodes while the old one fades, so it is usually ready by the time
            // the fade reaches the bottom. Nothing upcoming and nothing starting means nothing
            // worth decoding.
            if (_director.Upcoming is { } next)
            {
                _prefetch.Want(_picker.Peek(next));
            }
            else if (_starting is null)
            {
                _prefetch.Forget();
            }

            var ready = _instance is not null && !_playRefused
                && string.Equals(_instanceTrack, _director.Current, StringComparison.Ordinal);
            _director.Advance(delta, ready);
            if (_director.Started is { } track)
            {
                // The director has already faded the old track out.
                ReleaseSound();
                _starting = (track, _picker.FileFor(track));
            }

            if (_starting is { } starting)
            {
                TryBuild(starting.Track, starting.File);
            }
            else if (_playRefused)
            {
                TryPlay();
            }

            // The state read asks OpenAL, so it stays inside this catch.
            if (_starting is null && !_playRefused
                && _instance is { IsLooped: false, State: SoundState.Stopped }
                && string.Equals(_instanceTrack, _director.Current, StringComparison.Ordinal))
            {
                _director.MarkEnded();
            }
        }
        catch (Exception ex) when (IsUnplayable(ex))
        {
            ReleaseSound();
            TurnOff(ex);
        }

        ApplyVolume();
    }

    private void TryBuild(string track, string file)
    {
        if (!_prefetch.TryTake(file, out var clip))
        {
            return;
        }

        _starting = null;
        var channels = clip.Channels == 1 ? AudioChannels.Mono : AudioChannels.Stereo;
        _effect = new SoundEffect(clip.Pcm, clip.SampleRate, channels);
        _instance = _effect.CreateInstance();
        _instance.IsLooped = MusicCatalog.Repeats(track);

        // Silent on arrival; the director fades it up from zero.
        _instance.Volume = 0f;
        _instanceTrack = track;
        TryPlay();
    }

    /// <summary>
    /// MonoGame refuses a play while every OpenAL source it allows (256 on desktop) is sounding,
    /// which a burst of cues could reach. The music is not worth a crash or a lost session over
    /// that, so the instance waits and asks again next frame, and the fade waits with it.
    /// </summary>
    private void TryPlay()
    {
        try
        {
            _instance?.Play();
            _playRefused = false;
        }
        catch (InstancePlayLimitException)
        {
            _playRefused = true;
        }
    }

    /// <summary>
    /// The worker's half: read the bytes and decode them. Nothing here may touch OpenAL. Damage to
    /// the pack surfaces as a <see cref="AudioContentException"/> and a track the decoder refuses as one
    /// of the types <see cref="IsUnplayable"/> names; either reaches <see cref="Update"/> on the
    /// update thread and turns the music off.
    /// </summary>
    private WavClip Decode(string file, CancellationToken cancel)
    {
        cancel.ThrowIfCancellationRequested();
        var audio = _audio ?? throw new InvalidOperationException("The music player has no audio pack.");
        return OggDecoder.Decode(audio.Read(EntryOf(file)), file, cancel);
    }

    /// <summary>The recording's decode: on this thread, with a failure kept for <see cref="TrackPrefetch.TryTake"/> to rethrow as a worker's would be.</summary>
    private Task<WavClip> DecodeNow(string file, CancellationToken cancel)
    {
        try
        {
            return Task.FromResult(Decode(file, cancel));
        }
        catch (Exception ex) when (IsUnplayable(ex))
        {
            return Task.FromException<WavClip>(ex);
        }
    }

    /// <summary>
    /// What turns the music off rather than ending the run: no device, a misuse of the audio host,
    /// a damaged pack, or a track the decoder or the sound refuses (NVorbis reports bad data as
    /// invalid data, an unsupported feature, a short read or a bad argument).
    /// </summary>
    private static bool IsUnplayable(Exception ex) => AudioDevice.IsMissing(ex)
        || ex is InvalidOperationException or ArgumentException or InvalidDataException or NotSupportedException
            or IOException or AudioContentException;

    /// <summary>
    /// Releasing a sound reaches for the OpenAL controller, which has already gone on a machine
    /// with no working audio device and during shutdown: once the controller is destroyed, its
    /// <c>Instance</c> throws <see cref="NoAudioHardwareException"/>. Losing the handle is the
    /// worst that a failure here costs, and the process is on its way out, so it is swallowed
    /// rather than thrown through <see cref="Dispose"/>. A null reference is caught too: no path in
    /// MonoGame 3.8.5.1 was found to raise one here, but a crash on exit costs more than a lost handle.
    /// </summary>
    private void ReleaseSound()
    {
        try
        {
            _instance?.Stop();
            _instance?.Dispose();
            _effect?.Dispose();
        }
        catch (Exception ex) when (AudioDevice.IsMissing(ex) || ex is InvalidOperationException or NullReferenceException)
        {
            // Nothing left to release.
        }
        finally
        {
            _instance = null;
            _effect = null;
            _instanceTrack = null;
            _playRefused = false;
        }
    }

    private void ApplyVolume()
    {
        if (_instance is null)
        {
            return;
        }

        try
        {
            _instance.Volume = (float)_director.VolumeFor(_gain);
        }
        catch (Exception ex) when (AudioDevice.IsMissing(ex) || ex is InvalidOperationException)
        {
            ReleaseSound();
            TurnOff(ex);
        }
    }

    /// <summary>
    /// Music goes quiet for the session rather than crash the game, but says why on the console:
    /// an <see cref="InvalidOperationException"/> may be a missing device or a misuse of the audio
    /// host, and only the message tells the two apart.
    /// </summary>
    private void TurnOff(Exception ex)
    {
        if (IsAvailable)
        {
            Console.Error.WriteLine($"Music is off for this session: {ex}");
        }

        IsAvailable = false;
    }

    /// <summary>A decode still running on the worker is cancelled; it holds nothing but bytes.</summary>
    public void Dispose()
    {
        if (_disposed)
        {
            return;
        }

        _disposed = true;
        _prefetch.Dispose();
        ReleaseSound();
    }
}
