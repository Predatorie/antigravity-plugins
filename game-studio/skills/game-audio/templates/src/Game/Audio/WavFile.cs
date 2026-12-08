#nullable enable

namespace GameAudioTemplate;

/// <summary>
/// The PCM of one sound file plus the format the engine needs to play it.
/// </summary>
internal sealed record WavClip(byte[] Pcm, int SampleRate, int Channels);

/// <summary>
/// A reader for the one cue format the game ships: 16-bit PCM in a RIFF/WAVE container, read from
/// the audio pack. It is deliberately narrow. Anything else, including the compressed formats the
/// source packs are authored in, is converted ahead of the build rather than decoded at runtime,
/// so a malformed cue fails at startup with a message naming it.
/// </summary>
internal static class WavFile
{
    /// <summary>Bigger than any cue the game ships, small enough that a hostile file cannot exhaust memory.</summary>
    public const int MaxBytes = 4 * 1024 * 1024;

    public const int RequiredBitsPerSample = 16;

    /// <summary>The range MonoGame's <c>SoundEffect</c> accepts; outside it the constructor throws its own exception.</summary>
    public const int MinSampleRate = 8000;
    public const int MaxSampleRate = 48000;

    private const int PcmFormatTag = 1;
    private const int HeaderBytes = 12;
    private const int ChunkHeaderBytes = 8;
    private const int MinFormatChunkBytes = 16;
    private const int MaxChannels = 2;
    private const int BitsPerByte = 8;
    private const int ChunkAlignment = 2;

    private const string RiffTag = "RIFF";
    private const string WaveTag = "WAVE";
    private const string FormatTag = "fmt ";
    private const string DataTag = "data";

    // Offsets into the RIFF header and the fmt chunk body.
    private const int WaveTagOffset = 8;
    private const int ChunkSizeOffset = 4;
    private const int FmtChannelsOffset = 2;
    private const int FmtSampleRateOffset = 4;
    private const int FmtBitsOffset = 14;

    /// <summary>A cue as the shipped build holds it: an entry in the audio pack, held to the same size limit as a file.</summary>
    public static WavClip Read(AudioPack pack, string entry)
    {
        ArgumentNullException.ThrowIfNull(pack);
        ArgumentException.ThrowIfNullOrWhiteSpace(entry);
        var length = pack.LengthOf(entry);
        if (length > MaxBytes)
        {
            throw new AudioContentException($"Sound '{entry}' is {length} bytes; the limit is {MaxBytes}.");
        }

        return Parse(pack.Read(entry), entry);
    }

    /// <summary>Exposed so tests can feed bytes straight in without touching the file system.</summary>
    public static WavClip Parse(byte[] bytes, string source)
    {
        ArgumentNullException.ThrowIfNull(bytes);
        ArgumentException.ThrowIfNullOrWhiteSpace(source);

        if (bytes.Length < HeaderBytes
            || !Matches(bytes, 0, RiffTag)
            || !Matches(bytes, WaveTagOffset, WaveTag))
        {
            throw new AudioContentException($"Sound file '{source}' is not a RIFF/WAVE file.");
        }

        var channels = 0;
        var sampleRate = 0;
        var bits = 0;
        var formatSeen = false;

        var offset = HeaderBytes;
        while (offset + ChunkHeaderBytes <= bytes.Length)
        {
            var size = BitConverter.ToInt32(bytes, offset + ChunkSizeOffset);
            var body = offset + ChunkHeaderBytes;
            // Compared as a remainder, not body + size, which wraps for a size near int.MaxValue.
            if (size < 0 || size > bytes.Length - body)
            {
                throw new AudioContentException($"Sound file '{source}' has a chunk running past the end of the file.");
            }

            if (Matches(bytes, offset, FormatTag))
            {
                if (size < MinFormatChunkBytes)
                {
                    throw new AudioContentException($"Sound file '{source}' has a short format chunk.");
                }

                var tag = BitConverter.ToInt16(bytes, body);
                if (tag != PcmFormatTag)
                {
                    throw new AudioContentException($"Sound file '{source}' is format {tag}; only uncompressed PCM is supported.");
                }

                channels = BitConverter.ToInt16(bytes, body + FmtChannelsOffset);
                sampleRate = BitConverter.ToInt32(bytes, body + FmtSampleRateOffset);
                bits = BitConverter.ToInt16(bytes, body + FmtBitsOffset);
                formatSeen = true;
            }
            else if (Matches(bytes, offset, DataTag))
            {
                if (!formatSeen)
                {
                    throw new AudioContentException($"Sound file '{source}' has its data chunk before its format chunk.");
                }

                Validate(channels, sampleRate, bits, size, source);
                return new WavClip(bytes.AsSpan(body, size).ToArray(), sampleRate, channels);
            }

            // Chunks are word-aligned, so an odd size is followed by a pad byte.
            offset = body + size + (size % ChunkAlignment);
        }

        throw new AudioContentException($"Sound file '{source}' has no data chunk.");
    }

    private static void Validate(int channels, int sampleRate, int bits, int dataBytes, string source)
    {
        if (bits != RequiredBitsPerSample)
        {
            throw new AudioContentException($"Sound file '{source}' is {bits}-bit; the game plays {RequiredBitsPerSample}-bit PCM.");
        }

        if (channels is not (1 or MaxChannels))
        {
            throw new AudioContentException($"Sound file '{source}' has {channels} channels; expected mono or stereo.");
        }

        if (sampleRate is < MinSampleRate or > MaxSampleRate)
        {
            throw new AudioContentException(
                $"Sound file '{source}' declares a sample rate of {sampleRate}; the engine plays {MinSampleRate} to {MaxSampleRate} Hz.");
        }

        if (dataBytes == 0)
        {
            throw new AudioContentException($"Sound file '{source}' has no samples.");
        }

        var frameBytes = channels * (RequiredBitsPerSample / BitsPerByte);
        if (dataBytes % frameBytes != 0)
        {
            throw new AudioContentException($"Sound file '{source}' ends mid-frame.");
        }
    }

    private static bool Matches(byte[] bytes, int offset, string tag)
    {
        for (var i = 0; i < tag.Length; i++)
        {
            if (bytes[offset + i] != tag[i])
            {
                return false;
            }
        }

        return true;
    }
}
