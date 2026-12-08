#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// Chooses which recording of a track plays each time it starts. The draw comes from the run seed,
/// never from a free <see cref="Random"/>, so the same seed and the same sequence of screens play
/// the same music: a seeded replay or a recorded take sounds the same twice, while two unseeded
/// runs differ. A track with one file never draws, so giving a track an alternate does not
/// reshuffle any other track's picks.
/// </summary>
internal sealed class MusicPicker
{
    /// <summary>Mixed into the run seed so the music's draws never line up with the gameplay's own stream.</summary>
    private const int MusicStream = 0x6D757369;

    private readonly Random _random;
    private readonly Func<string, IReadOnlyList<string>> _filesOf;
    private readonly Dictionary<string, string> _drawn = new(StringComparer.Ordinal);

    /// <param name="filesOf">The recordings of a track; <see cref="MusicCatalog.FilesOf"/> unless a test gives its own.</param>
    public MusicPicker(int runSeed, Func<string, IReadOnlyList<string>>? filesOf = null)
    {
        _random = new Random(runSeed ^ MusicStream);
        _filesOf = filesOf ?? MusicCatalog.FilesOf;
    }

    /// <summary>The recording the track's next start will play, so it can be decoded ahead of the start.</summary>
    /// <remarks>
    /// A peek draws once and keeps the draw for that track until a start takes it, so peeking
    /// again, or a track that is asked for and then dropped before it starts, never spends a second
    /// draw: each start still costs exactly one.
    /// </remarks>
    public string Peek(string track)
    {
        if (_drawn.TryGetValue(track, out var file))
        {
            return file;
        }

        var files = _filesOf(track);
        file = files.Count == 1 ? files[0] : files[_random.Next(files.Count)];
        _drawn[track] = file;
        return file;
    }

    /// <summary>The recording this start plays: the peeked one if there was a peek, otherwise a fresh draw.</summary>
    public string FileFor(string track)
    {
        var file = Peek(track);
        _drawn.Remove(track);
        return file;
    }
}
