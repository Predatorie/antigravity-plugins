#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// Gathers the shipped sound effects and music into one <see cref="AudioPack"/>. Every WAV under
/// sounds/, every OGG under music/ and every track <see cref="OggEncoder"/> made from music-src/
/// goes in. A licence notice (.md) stays loose beside the game, where it belongs; anything else in
/// those folders fails the pack, so a stray MP3 can never reach a build as a loose file.
/// </summary>
public static class AudioPacker
{
    public const string SoundsFolder = "sounds";
    public const string MusicFolder = "music";

    private const string WavExtension = ".wav";
    private const string OggExtension = ".ogg";
    internal const string NoticeExtension = ".md";
    private const string MacFolderMetadata = ".DS_Store";
    private const string WindowsThumbnailCache = "Thumbs.db";
    private const string AppleDoublePrefix = "._";

    private static readonly byte[] RiffBytes = "RIFF"u8.ToArray();
    private static readonly byte[] WaveBytes = "WAVE"u8.ToArray();
    private const int RiffHeaderBytes = 12;

    private static ReadOnlySpan<byte> Riff => RiffBytes;

    private static ReadOnlySpan<byte> Wave => WaveBytes;

    /// <summary>
    /// Writes the pack and returns how many files went into it. <paramref name="encodedMusic"/> is
    /// the encoder's output folder; its tracks are stored under music/, beside the ones the
    /// content already holds as OGG.
    /// </summary>
    public static int Pack(string contentRoot, string? encodedMusic, string output)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(contentRoot);
        ArgumentException.ThrowIfNullOrWhiteSpace(output);
        var entries = new Dictionary<string, byte[]>(StringComparer.Ordinal);
        Collect(Path.Combine(contentRoot, SoundsFolder), SoundsFolder, WavExtension, CheckWav, entries);
        Collect(Path.Combine(contentRoot, MusicFolder), MusicFolder, OggExtension, OggCheck.Verify, entries);
        if (encodedMusic is not null)
        {
            CollectEncoded(encodedMusic, entries);
        }

        AudioPackWriter.Write(output, entries);
        return entries.Count;
    }

    /// <summary>The desktop's own files (.DS_Store, AppleDouble ._ files, Thumbs.db) are not content.</summary>
    internal static bool IsSystemClutter(string fileName) =>
        fileName is MacFolderMetadata or WindowsThumbnailCache || fileName.StartsWith(AppleDoublePrefix, StringComparison.Ordinal);

    internal static bool HasExtension(string file, string extension) =>
        string.Equals(Path.GetExtension(file), extension, StringComparison.OrdinalIgnoreCase);

    private static void Collect(string root, string folder, string extension, CheckFile check, Dictionary<string, byte[]> entries)
    {
        if (!Directory.Exists(root))
        {
            return;
        }

        foreach (var path in Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories).Order(StringComparer.Ordinal))
        {
            var fileName = Path.GetFileName(path);
            if (IsSystemClutter(fileName) || HasExtension(fileName, NoticeExtension))
            {
                continue;
            }

            var name = EntryName(folder, root, path);
            if (!HasExtension(fileName, extension))
            {
                throw new AudioContentException($"'{name}' is not a {extension} file, and nothing else is shipped from {folder}/.");
            }

            Add(name, path, check, entries);
        }
    }

    /// <summary>The encoder also leaves a hash stamp beside each track; only the tracks are packed.</summary>
    private static void CollectEncoded(string root, Dictionary<string, byte[]> entries)
    {
        if (!Directory.Exists(root))
        {
            return;
        }

        foreach (var path in Directory.EnumerateFiles(root, "*" + OggExtension, SearchOption.AllDirectories).Order(StringComparer.Ordinal))
        {
            var name = EntryName(MusicFolder, root, path);
            if (entries.ContainsKey(name))
            {
                throw new AudioContentException(
                    $"'{name}' comes from both music/ and music-src/; keep one of them.");
            }

            Add(name, path, OggCheck.Verify, entries);
        }
    }

    private static string EntryName(string folder, string root, string path) =>
        folder + "/" + Path.GetRelativePath(root, path).Replace(Path.DirectorySeparatorChar, '/');

    private static void Add(string name, string path, CheckFile check, Dictionary<string, byte[]> entries)
    {
        if (!AudioPack.IsValidName(name))
        {
            throw new AudioContentException($"'{name}' is not a valid audio pack name: use lower-case letters, digits, '_', '-' and '.'.");
        }

        if (new FileInfo(path).Length > AudioPack.MaxEntryBytes)
        {
            throw new AudioContentException($"'{name}' is larger than {AudioPack.MaxEntryBytes} bytes.");
        }

        var bytes = File.ReadAllBytes(path);
        check(bytes, name);
        entries.Add(name, bytes);
    }

    private delegate void CheckFile(ReadOnlySpan<byte> bytes, string name);

    /// <summary>The container only; the game's cue reader checks the format on load.</summary>
    internal static void CheckWav(ReadOnlySpan<byte> bytes, string name)
    {
        if (bytes.Length < RiffHeaderBytes || !bytes[..4].SequenceEqual(Riff) || !bytes[8..12].SequenceEqual(Wave))
        {
            throw new AudioContentException($"Sound file '{name}' is not a RIFF/WAVE file.");
        }
    }
}
