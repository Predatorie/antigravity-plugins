#nullable enable

using System.Runtime.ExceptionServices;

namespace GameAudioTemplate;

/// <summary>
/// The one music decode in flight, kept apart from <see cref="MusicPlayer"/> so it can be tested
/// without an audio device. It only hands out bytes: the decode itself is pure work on a worker
/// thread, and everything that touches OpenAL stays on the update thread that calls
/// <see cref="TryTake"/>.
///
/// It holds one file at a time. Asking for another, or <see cref="Forget"/>, cancels the previous
/// decode and drops it, and a taken clip is forgotten at once, so the PCM of a track that is
/// already playing is never kept twice and a track asked for and then dropped does not keep tens
/// of megabytes alive.
/// </summary>
internal sealed class TrackPrefetch : IDisposable
{
    private readonly Func<string, CancellationToken, Task<WavClip>> _start;
    private string? _file;
    private Task<WavClip>? _decode;
    private CancellationTokenSource? _cancel;

    /// <param name="start">Begins decoding one file and returns the task that completes with its PCM; it should stop early once the token is cancelled.</param>
    public TrackPrefetch(Func<string, CancellationToken, Task<WavClip>> start)
    {
        ArgumentNullException.ThrowIfNull(start);
        _start = start;
    }

    /// <summary>The file being decoded or waiting to be taken, or null.</summary>
    public string? Wanted => _file;

    /// <summary>Starts decoding a file unless it is the one already wanted. Safe to call every frame.</summary>
    public void Want(string file)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(file);
        if (string.Equals(file, _file, StringComparison.Ordinal))
        {
            return;
        }

        Forget();
        _file = file;
        _cancel = new CancellationTokenSource();
        _decode = _start(file, _cancel.Token);
    }

    /// <summary>Cancels and drops whatever is wanted. Safe to call every frame.</summary>
    public void Forget()
    {
        _cancel?.Cancel();
        _cancel?.Dispose();
        _cancel = null;
        _file = null;
        _decode = null;
    }

    /// <summary>Cancels the decode in flight, if any.</summary>
    public void Dispose() => Forget();

    /// <summary>
    /// The decoded clip, once the wanted file is ready; false while it is still decoding. Asking for
    /// a file that is not wanted starts it. A decode that failed throws its own exception here, on
    /// the caller's thread, once, and the file is forgotten so a later ask starts afresh.
    /// </summary>
    public bool TryTake(string file, out WavClip clip)
    {
        Want(file);
        clip = null!;
        if (_decode is not { IsCompleted: true } decode)
        {
            return false;
        }

        _cancel?.Dispose();
        _cancel = null;
        _file = null;
        _decode = null;
        if (decode.Exception is { } failure)
        {
            ExceptionDispatchInfo.Throw(failure.InnerException ?? failure);
        }

        clip = decode.Result;
        return true;
    }
}
