#nullable enable

using GameAudioTemplate;

const string EncodeVerb = "encode";
const string PackVerb = "pack";
const string SourceOption = "--source";
const string OutputOption = "--output";
const string ContentOption = "--content";
const string MusicOption = "--music";
const int BadArgumentsExitCode = 2;
const int FailedExitCode = 3;
const string Usage =
    "Usage: PackAudio encode --source <music-src dir> --output <dir>\n" +
    "       PackAudio pack --content <dir> [--music <encoded dir>] --output <file>";

if (args.Length == 0 || args[0] is not (EncodeVerb or PackVerb))
{
    Console.Error.WriteLine(Usage);
    return BadArgumentsExitCode;
}

var options = new Dictionary<string, string>(StringComparer.Ordinal);
for (var i = 1; i < args.Length; i++)
{
    if (args[i] is not (SourceOption or OutputOption or ContentOption or MusicOption) || i + 1 >= args.Length)
    {
        Console.Error.WriteLine($"Unexpected argument '{args[i]}'.");
        Console.Error.WriteLine(Usage);
        return BadArgumentsExitCode;
    }

    options[args[i]] = Path.GetFullPath(args[++i]);
}

try
{
    if (args[0] == EncodeVerb && options.TryGetValue(SourceOption, out var source) && options.TryGetValue(OutputOption, out var encodedOutput))
    {
        var count = OggEncoder.Encode(source, encodedOutput);
        Console.WriteLine($"Encoded {count} music tracks into {encodedOutput}");
        return 0;
    }

    if (args[0] == PackVerb && options.TryGetValue(ContentOption, out var content) && options.TryGetValue(OutputOption, out var pack))
    {
        var count = AudioPacker.Pack(content, options.GetValueOrDefault(MusicOption), pack);
        Console.WriteLine($"Packed {count} audio files into {pack}");
        return 0;
    }

    Console.Error.WriteLine(Usage);
    return BadArgumentsExitCode;
}
catch (AudioContentException ex)
{
    Console.Error.WriteLine(ex.Message);
    return FailedExitCode;
}
catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or ArgumentException)
{
    Console.Error.WriteLine($"The audio build step failed: {ex.Message}");
    return FailedExitCode;
}
