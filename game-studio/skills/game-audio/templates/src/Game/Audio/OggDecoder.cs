#nullable enable

using System.Buffers.Binary;
using NVorbis;

namespace GameAudioTemplate;

/// <summary>
/// Turns one Ogg Vorbis track into the 16-bit PCM a looping <c>SoundEffect</c> plays. It touches
/// no audio host, so <see cref="MusicPlayer"/> runs it on a worker thread and only builds the
/// sound on the update thread once the bytes are ready.
///
/// Two details are deliberate. The samples are read in bounded chunks and written with explicit
/// little-endian stores: Windows Defender once matched a sibling game's decoder that converted a
/// whole float buffer with hand-rolled byte shifts, and this shape cleared it with identical
/// output. And the PCM is trimmed to exactly the frames the stream holds, because padding at the
/// end of a looping buffer is silence at every seam. NVorbis 0.10.4 sometimes decodes part of a
/// packet past the last page's end position, which ffmpeg trims; that tail is dropped here, and a
/// stream that runs on further is refused.
/// </summary>
internal static class OggDecoder
{
    /// <summary>About six minutes of 44.1 kHz stereo. Checked before anything is allocated.</summary>
    public const long MaxPcmBytes = 64L * 1024 * 1024;

    public const int ChunkSamples = 16384;

    /// <summary>
    /// The longest tail past the reported end that is dropped rather than refused: one long
    /// Vorbis block at oggenc's settings. NVorbis left 448 frames on a valid oggenc track
    /// (Capsule Keeper's mus_retrigger, 2026-11-19), so one packet's worth is the margin. It holds
    /// for oggenc output only: an OGG from another encoder may use longer blocks, and it must pass
    /// the decode test before it ships.
    /// </summary>
    public const int MaxTailFrames = 2048;

    /// <summary>What <see cref="Kept"/> returns once the tail is too long to drop.</summary>
    public const int Refused = -1;

    private const int BytesPerSample = sizeof(short);
    private const int MaxChannels = 2;

    /// <param name="cancel">Checked between chunks, so a decode nobody wants any more stops early.</param>
    public static WavClip Decode(byte[] ogg, string name, CancellationToken cancel = default) => Decode(ogg, name, ChunkSamples, cancel);

    /// <param name="chunkSamples">Exposed so a test can prove the chunking leaves no seam in the output.</param>
    internal static WavClip Decode(byte[] ogg, string name, int chunkSamples, CancellationToken cancel = default)
    {
        ArgumentNullException.ThrowIfNull(ogg);
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(chunkSamples);

        using var reader = new VorbisReader(new MemoryStream(ogg, writable: false), closeOnDispose: true);
        var channels = reader.Channels;
        var sampleRate = reader.SampleRate;
        if (channels is not (1 or MaxChannels))
        {
            throw new InvalidDataException($"Music '{name}' has {channels} channels; only mono and stereo play.");
        }

        if (sampleRate is < WavFile.MinSampleRate or > WavFile.MaxSampleRate)
        {
            throw new InvalidDataException($"Music '{name}' is {sampleRate} Hz; the player takes {WavFile.MinSampleRate} to {WavFile.MaxSampleRate}.");
        }

        var frames = reader.TotalSamples;
        var maxFrames = MaxPcmBytes / (channels * BytesPerSample);
        if (frames <= 0 || frames > maxFrames)
        {
            throw new InvalidDataException($"Music '{name}' reports {frames} frames; the player takes up to {MaxPcmBytes} bytes of PCM.");
        }

        var capacity = frames * channels * BytesPerSample;

        // A whole number of frames per read, so a chunk never ends between a left and a right sample.
        var chunk = new float[Math.Max(channels, chunkSamples - (chunkSamples % channels))];
        var pcm = new byte[capacity];
        var written = 0;
        var tail = 0L;
        int read;
        while ((read = reader.ReadSamples(chunk, 0, chunk.Length)) > 0)
        {
            cancel.ThrowIfCancellationRequested();
            var keep = Kept(read, (pcm.Length - written) / BytesPerSample, ref tail, channels);
            if (keep == Refused)
            {
                throw new InvalidDataException($"Music '{name}' decodes more than {MaxTailFrames} frames past the {frames} frames its stream reports.");
            }

            for (var i = 0; i < keep; i++)
            {
                BinaryPrimitives.WriteInt16LittleEndian(pcm.AsSpan(written), ToPcm16(chunk[i]));
                written += BytesPerSample;
            }
        }

        return new WavClip(written == pcm.Length ? pcm : pcm[..written], sampleRate, channels);
    }

    /// <summary>
    /// How many of <paramref name="read"/> samples fit in the <paramref name="room"/> left, adding
    /// the rest to <paramref name="tail"/>. <see cref="Refused"/> once the tail passes <see cref="MaxTailFrames"/>.
    /// </summary>
    internal static int Kept(int read, int room, ref long tail, int channels)
    {
        var keep = Math.Min(read, room);
        tail += read - keep;
        return tail > (long)MaxTailFrames * channels ? Refused : keep;
    }

    /// <summary>Clamps before scaling, so a sample past full scale saturates instead of wrapping to the other sign.</summary>
    internal static short ToPcm16(float sample) =>
        float.IsNaN(sample) ? (short)0 : (short)(Math.Clamp(sample, -1f, 1f) * short.MaxValue);
}
