#nullable enable

using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

namespace GameAudioTemplate;

/// <summary>
/// Writes an <see cref="AudioPack"/>. The build runs it through the PackAudio tool;
/// the game never writes one.
/// </summary>
public static class AudioPackWriter
{
    private const string TempSuffix = ".tmp";

    /// <summary>
    /// Writes the entries in ordinal name order, so the same files always make the same bytes and
    /// an unchanged build leaves an identical pack.
    /// </summary>
    public static void Write(string path, IReadOnlyDictionary<string, byte[]> entries)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);
        ArgumentNullException.ThrowIfNull(entries);
        if (entries.Count > AudioPack.MaxEntries)
        {
            throw new ArgumentException($"{entries.Count} entries is more than an audio pack holds.", nameof(entries));
        }

        var ordered = entries.OrderBy(e => e.Key, StringComparer.Ordinal).ToList();
        foreach (var (name, bytes) in ordered)
        {
            ArgumentNullException.ThrowIfNull(bytes, nameof(entries));
            if (!AudioPack.IsValidName(name))
            {
                throw new ArgumentException($"'{name}' is not a valid audio pack entry name.", nameof(entries));
            }

            if (bytes.Length > AudioPack.MaxEntryBytes)
            {
                throw new ArgumentException($"Entry '{name}' is {bytes.Length} bytes; the limit is {AudioPack.MaxEntryBytes}.", nameof(entries));
            }
        }

        WriteAtomically(path, ordered);
    }

    /// <summary>
    /// Writes beside the target and moves it into place, so a build stopped half way leaves the
    /// old pack or none, never a torn one that fails its hash checks at play time.
    /// </summary>
    private static void WriteAtomically(string path, List<KeyValuePair<string, byte[]>> ordered)
    {
        if (Path.GetDirectoryName(path) is { Length: > 0 } folder)
        {
            Directory.CreateDirectory(folder);
        }

        var temp = path + TempSuffix;
        try
        {
            using (var stream = new FileStream(temp, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                WritePack(stream, ordered);
            }

            File.Move(temp, path, overwrite: true);
        }
        finally
        {
            File.Delete(temp);
        }
    }

    private static void WritePack(Stream output, List<KeyValuePair<string, byte[]>> ordered)
    {
        long offset = AudioPack.HeaderBytes + ordered.Sum(e => AudioPack.IndexEntryBytes(e.Key));
        output.Write(AudioPack.Magic);
        WriteInt32(output, AudioPack.Version);
        WriteInt32(output, ordered.Count);
        Span<byte> number = stackalloc byte[sizeof(long)];
        foreach (var (name, bytes) in ordered)
        {
            BinaryPrimitives.WriteUInt16LittleEndian(number, (ushort)name.Length);
            output.Write(number[..sizeof(ushort)]);
            output.Write(Encoding.ASCII.GetBytes(name));
            BinaryPrimitives.WriteInt64LittleEndian(number, offset);
            output.Write(number);
            WriteInt32(output, bytes.Length);
            output.Write(SHA256.HashData(bytes));
            offset += bytes.Length;
        }

        foreach (var (_, bytes) in ordered)
        {
            output.Write(bytes);
        }
    }

    private static void WriteInt32(Stream output, int value)
    {
        Span<byte> number = stackalloc byte[sizeof(int)];
        BinaryPrimitives.WriteInt32LittleEndian(number, value);
        output.Write(number);
    }
}
