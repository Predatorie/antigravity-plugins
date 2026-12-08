#nullable enable

using System.Reflection;

namespace GameAudioTemplate.Tests;

/// <summary>The folders the test project's build recorded: the repository's content and the game's output.</summary>
internal static class AudioPaths
{
    public static string ContentRoot => Metadata("GameAudioContentRoot");

    public static string GameOutput => Metadata("GameAudioOutputDirectory");

    /// <summary>
    /// The pack the game's build ships. The pack sits in a folder of the game's choosing, so the
    /// search goes down the tree; a build for a runtime or a publish adds a deeper copy, so the
    /// shallowest pack is the plain build's.
    /// </summary>
    public static AudioPack ShippedPack()
    {
        var shallowest = Directory.EnumerateFiles(GameOutput, AudioPack.FileName, SearchOption.AllDirectories)
            .GroupBy(path => path.Count(c => c == Path.DirectorySeparatorChar))
            .MinBy(group => group.Key)
            ?? throw new FileNotFoundException($"No {AudioPack.FileName} under {GameOutput}. Build the game first.");
        return AudioPack.Open(shallowest.Single());
    }

    private static string Metadata(string key) =>
        typeof(AudioPaths).Assembly.GetCustomAttributes<AssemblyMetadataAttribute>().Single(a => a.Key == key).Value!;
}
