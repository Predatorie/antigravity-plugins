#nullable enable

using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

namespace GameAudioTemplate;

/// <summary>
/// The shipped build's sound effects and music, in one file. The licences the cues and tracks were
/// bought under forbid letting the player lift them out of the game, and a loose WAV or OGG beside
/// the executable is exactly that, so the build packs them here and the game reads them back.
///
/// The layout is a magic, a version, an index and the payloads stored as they were given,
/// back to back in index order. Nothing is compressed (the music is already Ogg Vorbis) and nothing
/// is encrypted: a decrypt loop over a data blob is the shape a Windows Defender classifier once
/// matched in a sibling game, and a pack only has to keep the files from being playable where
/// they lie. Each entry carries the SHA-256 of its bytes, checked on every read, so a damaged
/// install fails with the entry's name rather than as a decoder fault deep in the audio.
///
/// <see cref="Open"/> reads and validates the index only; payloads are read on demand. Every read
/// opens its own stream, so a music decode on a worker thread and a cue load on the update thread
/// never share a position.
/// </summary>
public sealed class AudioPack
{
    public const string FileName = "audio.gapk";

    public const int Version = 1;

    /// <summary>
    /// Larger than the biggest track the game indexes, so the pack never refuses what the players
    /// would accept; each reader still applies its own limit.
    /// </summary>
    public const int MaxEntryBytes = 64 * 1024 * 1024;

    public const int MaxEntries = 4096;

    public const int MaxNameBytes = 128;

    /// <summary>Bounds the whole file before any of it is read, so a replaced pack cannot ask for an absurd index.</summary>
    public const long MaxPackBytes = 2L * 1024 * 1024 * 1024;

    public const int HashBytes = 32;

    private const int OffsetBytes = 8;
    private const int LengthBytes = 4;
    private const int NameLengthBytes = 2;

    private const string CurrentDirectory = ".";
    private const string ParentDirectory = "..";
    private const char FirstLetter = 'a';
    private const char LastLetter = 'z';
    private const char FirstDigit = '0';
    private const char LastDigit = '9';
    private const char Underscore = '_';
    private const char Hyphen = '-';
    private const char Dot = '.';

    private static readonly byte[] MagicBytes = "GAUDIOPK"u8.ToArray();

    internal static ReadOnlySpan<byte> Magic => MagicBytes;

    internal static int HeaderBytes => Magic.Length + sizeof(int) + sizeof(int);

    private readonly string _path;
    private readonly Dictionary<string, Entry> _entries;

    private AudioPack(string path, Dictionary<string, Entry> entries)
    {
        _path = path;
        _entries = entries;
    }

    public IReadOnlyCollection<string> Names => _entries.Keys;

    public bool Contains(string name)
    {
        ArgumentNullException.ThrowIfNull(name);
        return _entries.ContainsKey(name);
    }

    /// <summary>
    /// The name an entry is stored under: a folder below the content root, a file name and its
    /// extension, joined with forward slashes on every platform. The folder may be nested
    /// ("sounds/boss"); each of its parts must be a <see cref="IsValidSegment">valid segment</see>.
    /// </summary>
    public static string EntryName(string folder, string name, string extension)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(folder);
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        ArgumentNullException.ThrowIfNull(extension);
        var entry = $"{folder}/{name}{extension}";
        if (!IsValidName(entry))
        {
            throw new ArgumentException($"'{entry}' is not a valid audio pack entry name.", nameof(name));
        }

        return entry;
    }

    /// <summary>
    /// Lower-case ASCII letters, digits, '_', '-' and '.', never "." or "..". Narrower than any file
    /// system's rules on purpose, so a pack written on one platform names the same entries on
    /// every other.
    /// </summary>
    public static bool IsValidSegment(string segment)
    {
        ArgumentNullException.ThrowIfNull(segment);
        return segment.Length > 0
            && segment is not CurrentDirectory and not ParentDirectory
            && segment.All(IsSegmentChar);
    }

    private static bool IsSegmentChar(char c) =>
        c is (>= FirstLetter and <= LastLetter) or (>= FirstDigit and <= LastDigit) or Underscore or Hyphen or Dot;

    public static bool IsValidName(string name)
    {
        ArgumentNullException.ThrowIfNull(name);
        return name.Length <= MaxNameBytes && name.Split('/').All(IsValidSegment);
    }

    public static AudioPack Open(string path)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);
        try
        {
            using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read);
            return new AudioPack(path, ReadIndex(stream, path));
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new AudioContentException($"Audio pack '{path}' could not be read: {ex.Message}", ex);
        }
    }

    /// <summary>The size of an entry, so a reader can apply its own limit before anything is read.</summary>
    public int LengthOf(string name)
    {
        ArgumentNullException.ThrowIfNull(name);
        return _entries.TryGetValue(name, out var entry)
            ? entry.Length
            : throw new AudioContentException($"Audio pack '{_path}' has no entry '{name}'.");
    }

    /// <summary>The bytes of one entry, checked against the hash the pack recorded for them.</summary>
    public byte[] Read(string name)
    {
        ArgumentNullException.ThrowIfNull(name);
        if (!_entries.TryGetValue(name, out var entry))
        {
            throw new AudioContentException($"Audio pack '{_path}' has no entry '{name}'.");
        }

        var bytes = new byte[entry.Length];
        try
        {
            using var stream = new FileStream(_path, FileMode.Open, FileAccess.Read, FileShare.Read);
            stream.Position = entry.Offset;
            stream.ReadExactly(bytes);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new AudioContentException($"Audio pack '{_path}' could not read entry '{name}': {ex.Message}", ex);
        }

        if (!SHA256.HashData(bytes).AsSpan().SequenceEqual(entry.Hash))
        {
            throw new AudioContentException($"Audio pack '{_path}' entry '{name}' does not match its recorded hash; the install is damaged.");
        }

        return bytes;
    }

    /// <summary>
    /// Refuses anything the writer would not produce: a wrong magic or version, a name outside the
    /// rules or seen twice, and payloads that are not laid end to end from the index to the last
    /// byte of the file. The strict layout is what makes overlap and trailing junk impossible
    /// without a separate check for each.
    /// </summary>
    private static Dictionary<string, Entry> ReadIndex(FileStream stream, string path)
    {
        var fileLength = stream.Length;
        if (fileLength > MaxPackBytes)
        {
            throw new AudioContentException($"Audio pack '{path}' is {fileLength} bytes; the limit is {MaxPackBytes}.");
        }

        var header = new byte[HeaderBytes];
        ReadOrRefuse(stream, header, path);
        if (!header.AsSpan(0, Magic.Length).SequenceEqual(Magic))
        {
            throw new AudioContentException($"'{path}' is not an audio pack.");
        }

        var version = BinaryPrimitives.ReadInt32LittleEndian(header.AsSpan(Magic.Length));
        if (version != Version)
        {
            throw new AudioContentException($"Audio pack '{path}' is version {version}; this build reads version {Version}.");
        }

        var count = BinaryPrimitives.ReadInt32LittleEndian(header.AsSpan(Magic.Length + sizeof(int)));
        if (count is < 0 or > MaxEntries)
        {
            throw new AudioContentException($"Audio pack '{path}' claims {count} entries; the limit is {MaxEntries}.");
        }

        var pending = new List<(string Name, long Offset, int Length, byte[] Hash)>(count);
        var fixedBytes = new byte[OffsetBytes + LengthBytes + HashBytes];
        var nameLength = new byte[NameLengthBytes];
        for (var i = 0; i < count; i++)
        {
            ReadOrRefuse(stream, nameLength, path);
            var length = BinaryPrimitives.ReadUInt16LittleEndian(nameLength);
            if (length is 0 or > MaxNameBytes)
            {
                throw new AudioContentException($"Audio pack '{path}' entry {i} has a name of {length} bytes.");
            }

            var nameBytes = new byte[length];
            ReadOrRefuse(stream, nameBytes, path);
            var name = Encoding.ASCII.GetString(nameBytes);
            if (!IsValidName(name) || !Encoding.ASCII.GetBytes(name).AsSpan().SequenceEqual(nameBytes))
            {
                throw new AudioContentException($"Audio pack '{path}' entry {i} has an invalid name.");
            }

            ReadOrRefuse(stream, fixedBytes, path);
            var offset = BinaryPrimitives.ReadInt64LittleEndian(fixedBytes);
            var size = BinaryPrimitives.ReadInt32LittleEndian(fixedBytes.AsSpan(OffsetBytes));
            if (size is < 0 or > MaxEntryBytes)
            {
                throw new AudioContentException($"Audio pack '{path}' entry '{name}' is {size} bytes; the limit is {MaxEntryBytes}.");
            }

            pending.Add((name, offset, size, fixedBytes.AsSpan(OffsetBytes + LengthBytes).ToArray()));
        }

        var entries = new Dictionary<string, Entry>(count, StringComparer.Ordinal);
        var expected = stream.Position;
        foreach (var (name, offset, size, hash) in pending)
        {
            if (offset != expected)
            {
                throw new AudioContentException($"Audio pack '{path}' entry '{name}' does not start where the previous one ended.");
            }

            if (!entries.TryAdd(name, new Entry(offset, size, hash)))
            {
                throw new AudioContentException($"Audio pack '{path}' names '{name}' twice.");
            }

            expected += size;
        }

        if (expected != fileLength)
        {
            throw new AudioContentException($"Audio pack '{path}' is {fileLength} bytes but its index accounts for {expected}.");
        }

        return entries;
    }

    private static void ReadOrRefuse(Stream stream, byte[] buffer, string path)
    {
        try
        {
            stream.ReadExactly(buffer);
        }
        catch (EndOfStreamException ex)
        {
            throw new AudioContentException($"Audio pack '{path}' ends inside its index.", ex);
        }
    }

    internal static int IndexEntryBytes(string name) =>
        NameLengthBytes + Encoding.ASCII.GetByteCount(name) + OffsetBytes + LengthBytes + HashBytes;

    private sealed record Entry(long Offset, int Length, byte[] Hash);
}
