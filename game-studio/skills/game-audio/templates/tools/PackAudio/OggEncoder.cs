#nullable enable

using System.ComponentModel;
using System.Diagnostics;
using System.Security.Cryptography;

namespace GameAudioTemplate;

/// <summary>
/// Encodes each music source WAV under content/music-src/ to Ogg Vorbis with oggenc, at one
/// quality for every game, into a build folder that is never committed. libvorbis through oggenc
/// is the encoder because the ffmpeg builds on the team's machines lack it.
///
/// A hash stamp beside each track (track.ogg.sha256) holds the hash of the WAV it came from and
/// of the encoder settings, so an unchanged source is not encoded again, a new setting encodes
/// every track again, and a track whose source is gone is deleted, so a
/// removed track never ships.
/// </summary>
public static class OggEncoder
{
    public const int Quality = 6;

    public const string SourceFolder = "music-src";

    private const string WavExtension = ".wav";
    private const string OggExtension = ".ogg";
    private const string StampExtension = ".sha256";
    private const string TempSuffix = ".tmp";
    private const string DefaultEncoder = "oggenc";
    private const string QuietFlag = "-Q";
    private const string QualityFlag = "-q";
    private const string OutputFlag = "-o";

    private const string InstallHint =
        "Install vorbis-tools: 'sudo dnf install vorbis-tools' (Fedora/Nobara), 'sudo apt install vorbis-tools' (Debian/Ubuntu), " +
        "'brew install vorbis-tools' (macOS). Windows has no vorbis-tools package in scoop or winget: download " +
        "oggenc2.88-1.3.7-x64.zip from https://www.rarewares.org/ogg-oggenc.php, check its SHA-256 against " +
        "game-studio/skills/game-audio/references/dotnet-game-audio.md, rename oggenc2.exe to oggenc.exe and put its folder on PATH.";

    private static readonly byte[] LfsPointerBytes = "version https://git-lfs.github.com/spec/v1"u8.ToArray();

    private static ReadOnlySpan<byte> LfsPointer => LfsPointerBytes;

    /// <summary>
    /// Brings <paramref name="outputRoot"/> in line with <paramref name="sourceRoot"/> and returns
    /// how many tracks were encoded this time. <paramref name="oggenc"/> is the program to run.
    /// </summary>
    public static int Encode(string sourceRoot, string outputRoot, string oggenc = DefaultEncoder)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(sourceRoot);
        ArgumentException.ThrowIfNullOrWhiteSpace(outputRoot);
        Directory.CreateDirectory(outputRoot);
        var wanted = new HashSet<string>(StringComparer.Ordinal);
        var encoded = 0;
        if (Directory.Exists(sourceRoot))
        {
            foreach (var source in Directory.EnumerateFiles(sourceRoot, "*", SearchOption.AllDirectories).Order(StringComparer.Ordinal))
            {
                var fileName = Path.GetFileName(source);
                if (AudioPacker.IsSystemClutter(fileName) || AudioPacker.HasExtension(fileName, AudioPacker.NoticeExtension))
                {
                    continue;
                }

                var relative = Path.GetRelativePath(sourceRoot, source);
                var name = SourceFolder + "/" + relative.Replace(Path.DirectorySeparatorChar, '/');
                if (!AudioPacker.HasExtension(fileName, WavExtension))
                {
                    throw new AudioContentException($"'{name}' is not a .wav file, and music-src/ holds only WAV sources.");
                }

                var track = Path.Combine(outputRoot, Path.ChangeExtension(relative, OggExtension));
                wanted.Add(Path.GetFullPath(track));
                if (EncodeOne(source, name, track, oggenc))
                {
                    encoded++;
                }
            }
        }

        DeleteOrphans(outputRoot, wanted);
        return encoded;
    }

    /// <summary>
    /// Every encoder argument but the paths. The stamp hashes this same list, so any setting added
    /// here encodes every track again.
    /// </summary>
    private static readonly string[] Settings =
        [QuietFlag, QualityFlag, Quality.ToString(System.Globalization.CultureInfo.InvariantCulture)];

    /// <summary>The source's bytes and the encoder settings, hashed without copying the source.</summary>
    private static string StampOf(byte[] source)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        hash.AppendData(source);
        foreach (var setting in Settings)
        {
            hash.AppendData(System.Text.Encoding.UTF8.GetBytes(setting + '\n'));
        }

        return Convert.ToHexString(hash.GetHashAndReset());
    }

    private static bool EncodeOne(string source, string name, string track, string oggenc)
    {
        var bytes = File.ReadAllBytes(source);
        if (bytes.AsSpan().StartsWith(LfsPointer))
        {
            throw new AudioContentException($"'{name}' is a Git LFS pointer, not audio. Run 'git lfs pull'.");
        }

        AudioPacker.CheckWav(bytes, name);
        var hash = StampOf(bytes);
        var stamp = track + StampExtension;
        if (File.Exists(track) && File.Exists(stamp) && File.ReadAllText(stamp) == hash)
        {
            return false;
        }

        Directory.CreateDirectory(Path.GetDirectoryName(track)!);
        var temp = track + TempSuffix;
        try
        {
            Run(oggenc, [.. Settings, OutputFlag, temp, source], name);
            OggCheck.Verify(File.ReadAllBytes(temp), name);
            File.Move(temp, track, overwrite: true);
            File.WriteAllText(stamp, hash);
        }
        finally
        {
            File.Delete(temp);
        }

        return true;
    }

    private static void Run(string oggenc, string[] arguments, string name)
    {
        var start = new ProcessStartInfo(oggenc) { RedirectStandardError = true, RedirectStandardOutput = true };
        foreach (var argument in arguments)
        {
            start.ArgumentList.Add(argument);
        }

        Process process;
        try
        {
            process = Process.Start(start) ?? throw new AudioContentException($"oggenc did not start for '{name}'.");
        }
        catch (Win32Exception ex)
        {
            throw new AudioContentException($"oggenc was not found on PATH, so '{name}' cannot be encoded. {InstallHint}", ex);
        }

        using (process)
        {
            var error = process.StandardError.ReadToEndAsync();
            process.StandardOutput.ReadToEnd();
            process.WaitForExit();
            if (process.ExitCode != 0)
            {
                throw new AudioContentException($"oggenc failed on '{name}' (exit {process.ExitCode}): {error.Result.Trim()}");
            }
        }
    }

    private static void DeleteOrphans(string outputRoot, HashSet<string> wanted)
    {
        foreach (var track in Directory.EnumerateFiles(outputRoot, "*" + OggExtension, SearchOption.AllDirectories))
        {
            if (!wanted.Contains(Path.GetFullPath(track)))
            {
                File.Delete(track);
                File.Delete(track + StampExtension);
            }
        }
    }
}
