#nullable enable

namespace GameAudioTemplate.Tests;

public sealed class OggEncoderTests : IDisposable
{
    private readonly string _folder = Directory.CreateTempSubdirectory("game-audio-encode-").FullName;

    public void Dispose() => Directory.Delete(_folder, recursive: true);

    private string Source => Path.Combine(_folder, OggEncoder.SourceFolder);

    private string Output => Path.Combine(_folder, "encoded");

    private void AddSource(string name)
    {
        Directory.CreateDirectory(Source);
        // Any cue the game ships will do: the encoder only needs a real WAV.
        var cue = Directory.EnumerateFiles(Path.Combine(AudioPaths.ContentRoot, AudioPacker.SoundsFolder), "*.wav", SearchOption.AllDirectories).Order(StringComparer.Ordinal).First();
        File.Copy(cue, Path.Combine(Source, name));
    }

    [Fact]
    public void A_git_lfs_pointer_is_refused_with_the_command_that_fixes_it()
    {
        Directory.CreateDirectory(Source);
        File.WriteAllText(Path.Combine(Source, "theme.wav"), "version https://git-lfs.github.com/spec/v1\noid sha256:00\nsize 1\n");
        var refused = Assert.Throws<AudioContentException>(() => OggEncoder.Encode(Source, Output));
        Assert.Contains("git lfs pull", refused.Message, StringComparison.Ordinal);
    }

    [Fact]
    public void A_missing_oggenc_is_reported_with_the_install_command_for_each_platform()
    {
        AddSource("theme.wav");
        var refused = Assert.Throws<AudioContentException>(() => OggEncoder.Encode(Source, Output, "oggenc-that-does-not-exist"));
        Assert.Contains("rarewares.org/ogg-oggenc.php", refused.Message, StringComparison.Ordinal);
        Assert.Contains("rename oggenc2.exe to oggenc.exe", refused.Message, StringComparison.Ordinal);
        Assert.Contains("brew install vorbis-tools", refused.Message, StringComparison.Ordinal);
    }

    [Fact]
    public void A_file_that_is_not_a_wav_is_refused_by_name()
    {
        Directory.CreateDirectory(Source);
        File.WriteAllText(Path.Combine(Source, "theme.mp3"), "not a wav");
        Assert.Contains("theme.mp3", Assert.Throws<AudioContentException>(() => OggEncoder.Encode(Source, Output)).Message, StringComparison.Ordinal);
    }

    [Fact]
    public void No_sources_encode_nothing_and_remove_tracks_left_from_a_deleted_source()
    {
        Directory.CreateDirectory(Output);
        File.WriteAllText(Path.Combine(Output, "old.ogg"), "stale");
        File.WriteAllText(Path.Combine(Output, "old.ogg.sha256"), "stale");
        Assert.Equal(0, OggEncoder.Encode(Source, Output, "oggenc-that-does-not-exist"));
        Assert.Empty(Directory.EnumerateFiles(Output));
    }

    [SkippableOggencFact]
    public void A_source_is_encoded_once_and_again_only_when_it_changes()
    {
        AddSource("theme.wav");
        Assert.Equal(1, OggEncoder.Encode(Source, Output));
        var track = Path.Combine(Output, "theme.ogg");
        OggCheck.Verify(File.ReadAllBytes(track), "theme.ogg");
        Assert.Equal(0, OggEncoder.Encode(Source, Output));

        File.AppendAllText(Path.Combine(Source, "theme.wav"), "\0\0");
        Assert.Equal(1, OggEncoder.Encode(Source, Output));
    }

    [SkippableOggencFact]
    public void A_stamp_from_other_encoder_settings_encodes_the_track_again()
    {
        AddSource("theme.wav");
        Assert.Equal(1, OggEncoder.Encode(Source, Output));

        // The stamp an encode at other settings would leave: the source hash alone.
        var source = File.ReadAllBytes(Path.Combine(Source, "theme.wav"));
        File.WriteAllText(Path.Combine(Output, "theme.ogg.sha256"), Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(source)));
        Assert.Equal(1, OggEncoder.Encode(Source, Output));
    }
}

/// <summary>Skips a test that needs oggenc on a machine without it, and says why.</summary>
internal sealed class SkippableOggencFactAttribute : FactAttribute
{
    public SkippableOggencFactAttribute()
    {
        var path = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
        var names = OperatingSystem.IsWindows() ? new[] { "oggenc.exe" } : ["oggenc"];
        if (!path.Split(Path.PathSeparator).Any(dir => names.Any(name => File.Exists(Path.Combine(dir, name)))))
        {
            Skip = "oggenc is not on PATH; see the install line in tools/PackAudio/OggEncoder.cs to run the encoder tests.";
        }
    }
}
