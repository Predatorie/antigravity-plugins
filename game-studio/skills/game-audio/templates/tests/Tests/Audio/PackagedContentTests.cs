#nullable enable

using System.Security.Cryptography;

namespace GameAudioTemplate.Tests;

/// <summary>
/// Reads what the game's build actually ships. The licences the audio was bought under forbid a
/// file the player can lift out of the folder (rule 1), so no WAV or OGG may reach the output, and
/// every cue and track must be in the pack, byte for byte or freshly encoded.
/// </summary>
public class PackagedContentTests
{
    private static readonly string[] AudioExtensions = [".wav", ".ogg", ".mp3", ".flac", ".opus"];

    [Fact]
    public void No_audio_file_ships_loose_and_the_pack_ships_once()
    {
        var shipped = Directory.EnumerateFiles(AudioPaths.GameOutput, "*", SearchOption.AllDirectories).ToArray();
        Assert.DoesNotContain(shipped, file => AudioExtensions.Contains(Path.GetExtension(file).ToLowerInvariant()));
        Assert.Single(shipped, file => Path.GetFileName(file) == AudioPack.FileName);
    }

    [Fact]
    public void Every_cue_and_ogg_track_is_in_the_pack_byte_for_byte()
    {
        var pack = AudioPaths.ShippedPack();
        var sources = Sources(AudioPacker.SoundsFolder, ".wav").Concat(Sources(AudioPacker.MusicFolder, ".ogg")).ToArray();
        Assert.NotEmpty(sources);
        foreach (var (entry, path) in sources)
        {
            Assert.True(
                SHA256.HashData(File.ReadAllBytes(path)).AsSpan().SequenceEqual(SHA256.HashData(pack.Read(entry))),
                $"Packed audio differs from its source: {entry}");
        }
    }

    [Fact]
    public void Every_music_source_is_in_the_pack_as_a_valid_ogg()
    {
        var pack = AudioPaths.ShippedPack();
        foreach (var (entry, _) in Sources(OggEncoder.SourceFolder, ".wav"))
        {
            var track = AudioPacker.MusicFolder + entry[OggEncoder.SourceFolder.Length..^".wav".Length] + ".ogg";
            OggCheck.Verify(pack.Read(track), track);
        }
    }

    private static IEnumerable<(string Entry, string Path)> Sources(string folder, string extension)
    {
        var root = Path.Combine(AudioPaths.ContentRoot, folder);
        return Directory.Exists(root)
            ? Directory.EnumerateFiles(root, "*" + extension, SearchOption.AllDirectories)
                .Select(path => (folder + "/" + Path.GetRelativePath(root, path).Replace(Path.DirectorySeparatorChar, '/'), path))
            : [];
    }
}
