#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// The game's own list of music: each track the game can ask for, the files it may play, and
/// whether it loops. This file belongs to the game. /game-audio new copies it once with the
/// harness's single track, and /game-audio check never compares it with the template.
///
/// A track's first file is its own name; an alternate recording is the name with a numbered
/// suffix, and no file belongs to two tracks. Each file is music/&lt;file&gt;.ogg in the pack,
/// shipped as content/music/&lt;file&gt;.ogg or encoded from content/music-src/&lt;file&gt;.wav.
/// </summary>
internal static class MusicCatalog
{
    public const string Menu = "tone";

    public static IReadOnlyList<string> Names { get; } = [Menu];

    private static readonly Dictionary<string, string[]> Alternates = new(StringComparer.Ordinal)
    {
        [Menu] = [Menu + "_2"],
    };

    /// <summary>Every file the build must ship, so the player can refuse a pack that lacks one at startup.</summary>
    public static IEnumerable<string> AllFiles => Names.SelectMany(FilesOf);

    /// <summary>The files a track may play, its own name first.</summary>
    public static IReadOnlyList<string> FilesOf(string track)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(track);
        if (!Names.Contains(track, StringComparer.Ordinal))
        {
            throw new ArgumentException($"'{track}' is not a music track.", nameof(track));
        }

        return Alternates.TryGetValue(track, out var more) ? [track, .. more] : [track];
    }

    /// <summary>False for a sting that plays once, such as a results screen.</summary>
    public static bool Repeats(string track) => true;
}
