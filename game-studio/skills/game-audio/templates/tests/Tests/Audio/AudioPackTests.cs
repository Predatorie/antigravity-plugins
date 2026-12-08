#nullable enable

using System.Buffers.Binary;



namespace GameAudioTemplate.Tests;

public sealed class AudioPackTests : IDisposable
{
    private const int HeaderBytes = 16;
    private const int FirstNameLengthAt = HeaderBytes;
    private const int FirstNameAt = FirstNameLengthAt + 2;

    // Both names are the same length, so a test can swap one for the other in place.
    private const string Cue = "sounds/aa.wav";
    private const string Track = "sounds/bb.wav";

    private readonly string _folder = Path.Combine(Path.GetTempPath(), "game-audio-pack-" + Guid.NewGuid().ToString("N"));

    public AudioPackTests() => Directory.CreateDirectory(_folder);

    public void Dispose() => Directory.Delete(_folder, recursive: true);

    private static Dictionary<string, byte[]> Entries() => new(StringComparer.Ordinal)
    {
        [Track] = [9, 8, 7, 6, 5],
        [Cue] = [1, 2, 3],
    };

    private string WritePack(IReadOnlyDictionary<string, byte[]> entries, string file = "audio.gapk")
    {
        var path = Path.Combine(_folder, file);
        AudioPackWriter.Write(path, entries);
        return path;
    }

    [Fact]
    public void A_written_pack_reads_back_every_entry_and_the_same_files_make_the_same_bytes()
    {
        var entries = Entries();
        entries["music/sub/cc.ogg"] = [42];
        var path = WritePack(entries);

        var pack = AudioPack.Open(path);
        Assert.Equal(entries.Keys.Order(StringComparer.Ordinal), pack.Names.Order(StringComparer.Ordinal));
        foreach (var (name, bytes) in entries)
        {
            Assert.Equal(bytes, pack.Read(name));
        }

        // Insertion order is not layout: an unchanged build must leave an identical pack.
        var reversed = entries.Reverse().ToDictionary(e => e.Key, e => e.Value, StringComparer.Ordinal);
        Assert.Equal(File.ReadAllBytes(path), File.ReadAllBytes(WritePack(reversed, "again.gapk")));
    }

    public static TheoryData<string> Damage() =>
    [
        "magic",
        "version",
        "count",
        "truncated index",
        "trailing byte",
        "gap before payload",
        "duplicate name",
        "upper-case name",
        "dot segment",
        "oversized entry",
    ];

    [Theory]
    [MemberData(nameof(Damage))]
    public void A_pack_the_writer_would_not_produce_is_refused_when_opened(string damage)
    {
        var bytes = File.ReadAllBytes(WritePack(Entries()));
        var secondNameAt = FirstNameAt + Cue.Length + 8 + 4 + AudioPack.HashBytes + 2;
        var firstOffsetAt = FirstNameAt + Cue.Length;
        switch (damage)
        {
            case "magic":
                bytes[0] = (byte)'X';
                break;
            case "version":
                BinaryPrimitives.WriteInt32LittleEndian(bytes.AsSpan(8), AudioPack.Version + 1);
                break;
            case "count":
                BinaryPrimitives.WriteInt32LittleEndian(bytes.AsSpan(12), AudioPack.MaxEntries + 1);
                break;
            case "truncated index":
                bytes = bytes[..(secondNameAt + 3)];
                break;
            case "trailing byte":
                bytes = [.. bytes, 0];
                break;
            case "gap before payload":
                var offset = BinaryPrimitives.ReadInt64LittleEndian(bytes.AsSpan(firstOffsetAt));
                BinaryPrimitives.WriteInt64LittleEndian(bytes.AsSpan(firstOffsetAt), offset + 1);
                break;
            case "duplicate name":
                Cue.Select(c => (byte)c).ToArray().CopyTo(bytes, secondNameAt);
                break;
            case "upper-case name":
                bytes[FirstNameAt + "sounds/".Length] = (byte)'A';
                break;
            case "dot segment":
                "sounds/..".Select(c => (byte)c).ToArray().CopyTo(bytes, FirstNameAt);
                bytes[FirstNameAt + "sounds/..".Length] = (byte)'/';
                break;
            case "oversized entry":
                BinaryPrimitives.WriteInt32LittleEndian(bytes.AsSpan(firstOffsetAt + 8), AudioPack.MaxEntryBytes + 1);
                break;
            default:
                throw new ArgumentOutOfRangeException(nameof(damage), damage, null);
        }

        var damaged = Path.Combine(_folder, "damaged.gapk");
        File.WriteAllBytes(damaged, bytes);
        Assert.Throws<AudioContentException>(() => AudioPack.Open(damaged));
    }

    [Fact]
    public void A_damaged_payload_is_refused_by_name_on_read_and_spares_the_other_entries()
    {
        var path = WritePack(Entries());
        var bytes = File.ReadAllBytes(path);
        bytes[^1] ^= 0xFF;
        File.WriteAllBytes(path, bytes);

        var pack = AudioPack.Open(path);
        Assert.Equal(Entries()[Cue], pack.Read(Cue));
        var refused = Assert.Throws<AudioContentException>(() => pack.Read(Track));
        Assert.Contains(Track, refused.Message, StringComparison.Ordinal);
        Assert.Throws<AudioContentException>(() => pack.Read("sounds/missing.wav"));
    }

    [Theory]
    [InlineData("sounds", "../hit", ".wav")]
    [InlineData("Sounds", "hit", ".wav")]
    [InlineData("sounds/../music", "hit", ".wav")]
    [InlineData("sounds", "h it", ".wav")]
    public void An_entry_name_that_could_differ_between_platforms_or_climb_out_is_refused(string folder, string name, string extension)
    {
        Assert.Throws<ArgumentException>(() => AudioPack.EntryName(folder, name, extension));
        Assert.Throws<ArgumentException>(() => AudioPackWriter.Write(Path.Combine(_folder, "x.gapk"), new Dictionary<string, byte[]>
        {
            [$"{folder}/{name}{extension}"] = [1],
        }));
    }

    [Fact]
    public void Every_shipped_track_passes_the_ogg_check()
    {
        var pack = AudioPaths.ShippedPack();
        var tracks = ShippedTracks(pack).ToList();
        Assert.NotEmpty(tracks);
        foreach (var track in tracks)
        {
            OggCheck.Verify(pack.Read(track), track);
        }
    }

    public static TheoryData<string> OggDamage() => ["flipped byte", "truncated", "second stream", "trailing data"];

    [Theory]
    [MemberData(nameof(OggDamage))]
    public void A_track_the_decoder_would_choke_on_fails_the_ogg_check(string damage)
    {
        var bytes = SmallestTrack();
        var secondPage = PageLength(bytes, 0);
        switch (damage)
        {
            case "flipped byte":
                bytes[bytes.Length / 2] ^= 0x01;
                break;
            case "truncated":
                bytes = bytes[..^10];
                break;
            case "second stream":
                // A second logical stream, as cover art adds: a page with another serial, its
                // checksum made good so only the stream structure is wrong.
                BinaryPrimitives.WriteUInt32LittleEndian(bytes.AsSpan(secondPage + 14), 0xC0FFEE);
                var page = bytes.AsSpan(secondPage, PageLength(bytes, secondPage));
                BinaryPrimitives.WriteUInt32LittleEndian(page[22..], OggCheck.PageCrc(page));
                break;
            case "trailing data":
                bytes = [.. bytes, .. "OggS"u8];
                break;
            default:
                throw new ArgumentOutOfRangeException(nameof(damage), damage, null);
        }

        Assert.Throws<AudioContentException>(() => OggCheck.Verify(bytes, "damaged.ogg"));
    }

    [Fact]
    public void The_packer_keeps_notices_loose_skips_clutter_and_refuses_anything_else()
    {
        var content = Path.Combine(_folder, "content");
        var sounds = Directory.CreateDirectory(Path.Combine(content, AudioPacker.SoundsFolder, "boss")).Parent!.FullName;
        var music = Directory.CreateDirectory(Path.Combine(content, AudioPacker.MusicFolder)).FullName;
        File.WriteAllBytes(Path.Combine(sounds, "boss", "roar.wav"), [.. "RIFF\0\0\0\0WAVE"u8]);
        File.WriteAllText(Path.Combine(sounds, "ATTRIBUTION.md"), "notice");
        File.WriteAllText(Path.Combine(sounds, ".DS_Store"), "clutter");
        File.WriteAllBytes(Path.Combine(music, "theme.ogg"), SmallestTrack());
        var output = Path.Combine(_folder, "out.gapk");

        Assert.Equal(2, AudioPacker.Pack(content, null, output));
        Assert.Equal(["music/theme.ogg", "sounds/boss/roar.wav"], AudioPack.Open(output).Names.Order(StringComparer.Ordinal));

        File.WriteAllText(Path.Combine(sounds, "stray.mp3"), "not shipped");
        Assert.Contains("stray.mp3", Assert.Throws<AudioContentException>(() => AudioPacker.Pack(content, null, output)).Message, StringComparison.Ordinal);
        File.Delete(Path.Combine(sounds, "stray.mp3"));

        File.WriteAllBytes(Path.Combine(sounds, "Loud.wav"), [.. "RIFF\0\0\0\0WAVE"u8]);
        Assert.Contains("Loud.wav", Assert.Throws<AudioContentException>(() => AudioPacker.Pack(content, null, output)).Message, StringComparison.Ordinal);
        File.Delete(Path.Combine(sounds, "Loud.wav"));

        File.WriteAllBytes(Path.Combine(sounds, "hit.WAV"), [.. "RIFF\0\0\0\0WAVE"u8]);
        Assert.Contains("lower-case", Assert.Throws<AudioContentException>(() => AudioPacker.Pack(content, null, output)).Message, StringComparison.Ordinal);
        File.Delete(Path.Combine(sounds, "hit.WAV"));

        File.WriteAllText(Path.Combine(sounds, "fake.wav"), "an mp3 renamed");
        Assert.Contains("fake.wav", Assert.Throws<AudioContentException>(() => AudioPacker.Pack(content, null, output)).Message, StringComparison.Ordinal);
    }

    /// <summary>The pack the build ships, so a track encoded from music-src/ is checked like one shipped as OGG.</summary>
    private static IEnumerable<string> ShippedTracks(AudioPack pack) =>
        pack.Names.Where(name => name.StartsWith(AudioPacker.MusicFolder + "/", StringComparison.Ordinal));

    private static byte[] SmallestTrack()
    {
        var pack = AudioPaths.ShippedPack();
        return pack.Read(ShippedTracks(pack).MinBy(pack.LengthOf)!);
    }

    private static int PageLength(byte[] file, int at)
    {
        var segments = file[at + 26];
        return 27 + segments + file.AsSpan(at + 27, segments).ToArray().Sum(lacing => lacing);
    }
}
