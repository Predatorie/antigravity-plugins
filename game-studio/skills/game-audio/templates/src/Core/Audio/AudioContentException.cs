#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// A pack, cue or track that the build or the game refuses. A bad pack at startup is a content
/// error like any other bad content file (rule 11), so the game reports it and stops.
/// </summary>
public sealed class AudioContentException : Exception
{
    public AudioContentException(string message)
        : base(message)
    {
    }

    public AudioContentException(string message, Exception inner)
        : base(message, inner)
    {
    }
}
