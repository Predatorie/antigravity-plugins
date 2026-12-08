#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// The volume envelope for the soundtrack, worked out without touching the audio host so it can
/// be tested. It owns what a single music channel cannot do for itself: a crossfade, which here
/// means fading the running track out before the next one starts rather than overlapping them,
/// and holding a new track silent until the host has it playing, since a track is decoded on a
/// worker and may arrive after the fade would have started. The loop itself needs nothing: a
/// track loops as one buffer, so the music player adds no gap for a duck to hide.
///
/// Time is fed in rather than read off a clock, so a fixed-step recording fades the same in every take.
/// </summary>
internal sealed class MusicDirector
{
    /// <summary>A track reaches full in a touch under half a second, which covers a screen change without dragging.</summary>
    public const double FadePerSecond = 2.2;

    private string? _current;
    private string? _pending;
    private string? _playing;
    private double _fade;
    private double _silence = 1;
    private bool _ended;

    /// <summary>The track that should be sounding, or null before anything has been asked for.</summary>
    public string? Current => _current;

    /// <summary>0 to 1. Every track starts at 0 so none blips at the previous one's volume.</summary>
    public double Fade => _fade;

    /// <summary>
    /// While true the volume falls to nothing at <see cref="FadePerSecond"/> and rises back when it
    /// clears. The track keeps playing and keeps its place, so the music returns mid-bar.
    /// </summary>
    public bool Silenced { get; set; }

    /// <summary>Set while a track is fading out to make way for another.</summary>
    public bool IsChanging => _pending is not null;

    /// <summary>
    /// True once the host has reported, through <see cref="MarkEnded"/>, that the current track
    /// played to its end. The next request clears it, so one ended track gives one next request.
    /// </summary>
    public bool Finished => _ended;

    /// <summary>
    /// The track the host will be told to start next, or null when nothing new is coming: the one
    /// waiting behind a fade, or a current track the host has not started yet. A pending track that
    /// is the one already playing is not upcoming, because the fade brings it back without a start.
    /// The host reads it to decode the track before <see cref="Started"/> asks for it.
    /// </summary>
    public string? Upcoming => (_pending ?? _current) is { } next && !string.Equals(next, _playing, StringComparison.Ordinal)
        ? next
        : null;

    /// <summary>
    /// Asks for a track. The same track twice running is ignored, which is what lets a caller ask
    /// every frame and lets several screens that share a track keep one unbroken play. After
    /// <see cref="Finished"/>, any track starts at once from silence, the ended one included: there
    /// is nothing left sounding to fade out.
    /// </summary>
    public void Request(string? track)
    {
        if (track is null)
        {
            _pending = null;
            _current = null;
            _playing = null;
            _fade = 0;
            _ended = false;
            return;
        }

        if (_ended)
        {
            _ended = false;
            _current = track;
            _pending = null;
            _playing = null;
            _fade = 0;
            return;
        }

        if (string.Equals(track, _current, StringComparison.Ordinal))
        {
            // Asked back before its fade-out finished: it never stopped, so it rises from where it is.
            _pending = null;
            return;
        }

        if (_current is null)
        {
            // Nothing playing, so take it straight away; the fade brings it up from silence.
            _current = track;
            _pending = null;
            _fade = 0;
            return;
        }

        _pending = track;
    }

    /// <summary>
    /// Set for exactly one <see cref="Advance"/> when the host should begin playing a track, which
    /// is whenever what should be sounding is not what the host was last told to play.
    /// </summary>
    public string? Started { get; private set; }

    /// <summary>
    /// Moves the fade. <paramref name="trackReady"/> is whether the host has the current track
    /// sounding; until it does, the fade waits at zero so the track rises from silence however long
    /// its decode took.
    /// </summary>
    public void Advance(TimeSpan delta, bool trackReady = true)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(delta.TotalSeconds);
        Started = null;
        var silenceStep = FadePerSecond * delta.TotalSeconds;
        _silence = Silenced ? Math.Max(0, _silence - silenceStep) : Math.Min(1, _silence + silenceStep);

        if (_pending is { } next)
        {
            _fade = Math.Max(0, _fade - (FadePerSecond * delta.TotalSeconds));
            if (_fade <= 0)
            {
                _current = next;
                _pending = null;
            }
        }
        else if (_current is not null && _fade < 1 && trackReady)
        {
            _fade = Math.Min(1, _fade + (FadePerSecond * delta.TotalSeconds));
        }

        if (_current is not null && !string.Equals(_current, _playing, StringComparison.Ordinal))
        {
            _playing = _current;
            Started = _current;
        }
    }

    /// <summary>
    /// The host's report that the track it was told to play has stopped by itself. Ignored while a
    /// change is under way or before the host was told to start the current track, since the stop
    /// then belongs to a track that is on its way out.
    /// </summary>
    public void MarkEnded()
    {
        if (_current is not null && _pending is null && string.Equals(_current, _playing, StringComparison.Ordinal))
        {
            _ended = true;
        }
    }

    /// <summary>The gain to hand the host: the player's setting, the fade and the silence together.</summary>
    public double VolumeFor(double settingGain) => Math.Clamp(settingGain, 0, 1) * _fade * _silence;
}
