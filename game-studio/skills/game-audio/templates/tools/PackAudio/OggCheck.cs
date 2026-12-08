#nullable enable

using System.Buffers.Binary;

namespace GameAudioTemplate;

/// <summary>
/// Checks the page structure of an Ogg Vorbis track before it is packed, so a file the game's
/// decoder would refuse fails the build by name instead of turning the music off on a player's
/// machine. It does not decode audio; the tests decode every shipped track.
///
/// The case that motivated it: a track exported with cover art carries a second, Theora, logical
/// stream, and NVorbis throws on it. A shipped track here must be exactly one Vorbis stream whose
/// pages are intact (each page's CRC checks) and run end to end to the file's last byte.
/// </summary>
public static class OggCheck
{
    private const int PageHeaderBytes = 27;
    private const int CrcOffset = 22;
    private const byte BeginningOfStream = 0x02;
    private const byte EndOfStream = 0x04;

    private const int HeaderTypeOffset = 5;
    private const int SerialOffset = 14;
    private const int SegmentCountOffset = 26;
    private const int BitsPerByte = 8;
    private const int CrcTopShift = 24;
    private const int CrcTableSize = 256;
    private const uint CrcTopBit = 0x80000000;

    private static readonly byte[] CaptureBytes = "OggS"u8.ToArray();
    private static readonly byte[] VorbisIdentificationBytes = "\u0001vorbis"u8.ToArray();

    private static ReadOnlySpan<byte> Capture => CaptureBytes;

    private static ReadOnlySpan<byte> VorbisIdentification => VorbisIdentificationBytes;

    private static readonly uint[] CrcTable = BuildCrcTable();

    public static void Verify(ReadOnlySpan<byte> file, string name)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        var position = 0;
        var pages = 0;
        uint serial = 0;
        var ended = false;
        while (position < file.Length)
        {
            if (ended)
            {
                throw new AudioContentException($"Music file '{name}' has data after its end-of-stream page.");
            }

            if (file.Length - position < PageHeaderBytes || !file.Slice(position, Capture.Length).SequenceEqual(Capture))
            {
                throw new AudioContentException($"Music file '{name}' has a broken Ogg page at byte {position}.");
            }

            var headerType = file[position + HeaderTypeOffset];
            var pageSerial = BinaryPrimitives.ReadUInt32LittleEndian(file[(position + SerialOffset)..]);
            var segments = file[position + SegmentCountOffset];
            var headerLength = PageHeaderBytes + segments;
            if (file.Length - position < headerLength)
            {
                throw new AudioContentException($"Music file '{name}' ends inside an Ogg page header.");
            }

            var bodyLength = 0;
            foreach (var lacing in file.Slice(position + PageHeaderBytes, segments))
            {
                bodyLength += lacing;
            }

            var pageLength = headerLength + bodyLength;
            if (file.Length - position < pageLength)
            {
                throw new AudioContentException($"Music file '{name}' ends inside an Ogg page.");
            }

            var page = file.Slice(position, pageLength);
            if (PageCrc(page) != BinaryPrimitives.ReadUInt32LittleEndian(page[CrcOffset..]))
            {
                throw new AudioContentException($"Music file '{name}' has an Ogg page at byte {position} that fails its checksum.");
            }

            var beginsStream = (headerType & BeginningOfStream) != 0;
            if (pages == 0)
            {
                if (!beginsStream || !page[headerLength..].StartsWith(VorbisIdentification))
                {
                    throw new AudioContentException($"Music file '{name}' does not open with a Vorbis stream.");
                }

                serial = pageSerial;
            }
            else if (beginsStream || pageSerial != serial)
            {
                throw new AudioContentException(
                    $"Music file '{name}' carries more than one stream (cover art is the usual cause); re-export it as audio only.");
            }

            ended = (headerType & EndOfStream) != 0;
            position += pageLength;
            pages++;
        }

        if (!ended)
        {
            throw new AudioContentException($"Music file '{name}' has no end-of-stream page; it is truncated.");
        }
    }

    /// <summary>
    /// Ogg's CRC-32 of one whole page: polynomial 0x04C11DB7, not reflected, initial value 0,
    /// computed as if the page's own CRC field were zero.
    /// </summary>
    public static uint PageCrc(ReadOnlySpan<byte> page)
    {
        uint crc = 0;
        for (var i = 0; i < page.Length; i++)
        {
            var value = i is >= CrcOffset and < CrcOffset + sizeof(uint) ? (byte)0 : page[i];
            crc = (crc << BitsPerByte) ^ CrcTable[(crc >> CrcTopShift) ^ value];
        }

        return crc;
    }

    private static uint[] BuildCrcTable()
    {
        const uint polynomial = 0x04C11DB7;
        var table = new uint[CrcTableSize];
        for (uint i = 0; i < table.Length; i++)
        {
            var r = i << CrcTopShift;
            for (var bit = 0; bit < BitsPerByte; bit++)
            {
                r = (r & CrcTopBit) != 0 ? (r << 1) ^ polynomial : r << 1;
            }

            table[i] = r;
        }

        return table;
    }
}
