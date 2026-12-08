#nullable enable

namespace GameAudioTemplate.Tests;

/// <summary>
/// The music path without an audio device: the decoder, the prefetch, the director's fades and the
/// picker's seeded draws. The director's track names are plain strings, so two made-up ones stand in
/// for a second and third track.
/// </summary>
public class MusicTests
{
    private const string Second = "second";
    private const string Third = "third";

    private static string MusicFolder() => Path.Combine(AudioPaths.ContentRoot, MusicPlayer.Folder);

    private static string PathOf(string file) =>
        Path.Combine(MusicFolder(), file + MusicPlayer.Extension);

    /// <summary>The pack the build ships, so a track encoded from music-src/ is tested like one shipped as OGG.</summary>
    private static byte[] TrackBytes(string file) => AudioPaths.ShippedPack().Read(MusicPlayer.EntryOf(file));

    /// <summary>A made-up track with two recordings, so the picker tests run whether or not the game's catalog has an alternate.</summary>
    private static readonly string[] TwoTakes = ["theme", "theme_2"];

    private static readonly Func<string, IReadOnlyList<string>> TakesOf = _ => TwoTakes;

    [Fact]
    public void Every_recording_of_every_track_ships_a_file()
    {
        Assert.NotEmpty(MusicCatalog.Names);
        foreach (var file in MusicCatalog.AllFiles)
        {
            var source = Path.Combine(AudioPaths.ContentRoot, OggEncoder.SourceFolder, file + ".wav");
            Assert.True(File.Exists(PathOf(file)) || File.Exists(source), $"Music file '{file}' is in neither music/ nor music-src/.");
        }
    }

    [Fact]
    public void The_player_indexes_every_track_and_refuses_a_pack_missing_one_or_holding_one_over_the_size_cap()
    {
        var root = Directory.CreateTempSubdirectory("game-audio-music-").FullName;
        var path = Path.Combine(root, AudioPack.FileName);
        try
        {
            var entries = MusicCatalog.AllFiles.ToDictionary(MusicPlayer.EntryOf, _ => new byte[] { 1 }, StringComparer.Ordinal);
            AudioPackWriter.Write(path, entries);
            using (var player = new MusicPlayer(AudioPack.Open(path)))
            {
                Assert.True(player.IsAvailable);
            }

            entries[MusicPlayer.EntryOf(MusicCatalog.Menu)] = new byte[MusicPlayer.MaxTrackBytes + 1];
            AudioPackWriter.Write(path, entries);
            var oversized = Assert.Throws<AudioContentException>(() => new MusicPlayer(AudioPack.Open(path)));
            Assert.Contains(MusicCatalog.Menu, oversized.Message, StringComparison.Ordinal);

            entries.Remove(MusicPlayer.EntryOf(MusicCatalog.Menu));
            AudioPackWriter.Write(path, entries);
            var missing = Assert.Throws<AudioContentException>(() => new MusicPlayer(AudioPack.Open(path)));
            Assert.Contains(MusicCatalog.Menu, missing.Message, StringComparison.Ordinal);
        }
        finally
        {
            Directory.Delete(root, recursive: true);
        }
    }

    [Fact]
    public void Every_shipped_track_decodes_to_exactly_the_frames_its_stream_reports()
    {
        Assert.All(MusicCatalog.AllFiles, file =>
        {
            var ogg = TrackBytes(file);
            using var reader = new NVorbis.VorbisReader(new MemoryStream(ogg), closeOnDispose: true);
            var clip = OggDecoder.Decode(ogg, file);

            // A loop is the whole buffer, so a frame of padding is a click at every seam.
            Assert.Equal(reader.TotalSamples * reader.Channels * sizeof(short), clip.Pcm.Length);
            Assert.Equal(reader.SampleRate, clip.SampleRate);
            Assert.Equal(reader.Channels, clip.Channels);
        });
    }

    [Fact]
    public void Decoding_in_small_chunks_gives_the_same_pcm_as_in_large_ones()
    {
        var file = MusicCatalog.AllFiles.MinBy(f => AudioPaths.ShippedPack().LengthOf(MusicPlayer.EntryOf(f)))!;
        var ogg = TrackBytes(file);

        // An odd chunk never divides the track, so every chunk boundary lands somewhere new.
        var large = OggDecoder.Decode(ogg, file);
        var small = OggDecoder.Decode(ogg, file, chunkSamples: 999);
        Assert.True(large.Pcm.AsSpan().SequenceEqual(small.Pcm), "Chunked decoding changed the PCM.");
    }

    [Fact]
    public void A_short_tail_past_the_reported_end_is_dropped_and_a_longer_one_refused()
    {
        const int stereo = 2;
        var tail = 0L;
        Assert.Equal(100, OggDecoder.Kept(100, 500, ref tail, stereo));
        Assert.Equal(0L, tail);

        // The last chunk overruns: what fits is kept and the rest is tail.
        Assert.Equal(400, OggDecoder.Kept(1296, 400, ref tail, stereo));
        Assert.Equal(896L, tail);

        Assert.Equal(0, OggDecoder.Kept((OggDecoder.MaxTailFrames * stereo) - 896, 0, ref tail, stereo));
        Assert.Equal(OggDecoder.Refused, OggDecoder.Kept(stereo, 0, ref tail, stereo));
    }

    [Theory]
    [InlineData(0f, 0)]
    [InlineData(1f, short.MaxValue)]
    [InlineData(-1f, -short.MaxValue)]
    [InlineData(1.5f, short.MaxValue)]
    [InlineData(-7f, -short.MaxValue)]
    [InlineData(float.PositiveInfinity, short.MaxValue)]
    [InlineData(float.NaN, 0)]
    public void A_sample_past_full_scale_saturates_rather_than_wrapping(float sample, short expected) =>
        Assert.Equal(expected, OggDecoder.ToPcm16(sample));

    [Fact]
    public void A_file_that_is_not_ogg_vorbis_is_refused_with_a_catchable_exception()
    {
        var notOgg = "This is a licence notice, not an Ogg Vorbis stream."u8.ToArray();
        var refused = Record.Exception(() => OggDecoder.Decode(notOgg, "notes"));
        Assert.True(refused is InvalidDataException or ArgumentException or EndOfStreamException, $"Decoding a text file threw {refused?.GetType()}, which the player does not catch.");
    }

    [Fact]
    public void The_prefetch_decodes_a_wanted_file_once_and_hands_it_over_once()
    {
        var starts = new List<string>();
        var decodes = new Dictionary<string, TaskCompletionSource<WavClip>>();
        var prefetch = new TrackPrefetch((file, _) =>
        {
            starts.Add(file);
            decodes[file] = new TaskCompletionSource<WavClip>();
            return decodes[file].Task;
        });

        prefetch.Want("a");
        prefetch.Want("a");
        Assert.False(prefetch.TryTake("a", out _));
        Assert.Equal(["a"], starts);

        var clip = new WavClip([1, 2], 44100, 1);
        decodes["a"].SetResult(clip);
        Assert.True(prefetch.TryTake("a", out var taken));
        Assert.Same(clip, taken);

        // Taken means forgotten, so the playing track's PCM is not held twice.
        Assert.Null(prefetch.Wanted);
        Assert.False(prefetch.TryTake("a", out _));
        Assert.Equal(["a", "a"], starts);
    }

    [Fact]
    public void A_newer_want_abandons_the_older_decode_and_a_failed_decode_throws_once_on_the_caller()
    {
        var decodes = new Dictionary<string, TaskCompletionSource<WavClip>>();
        var tokens = new Dictionary<string, CancellationToken>();
        var prefetch = new TrackPrefetch((file, cancel) =>
        {
            tokens[file] = cancel;
            return (decodes[file] = new TaskCompletionSource<WavClip>()).Task;
        });

        prefetch.Want("old");
        prefetch.Want("new");
        Assert.True(tokens["old"].IsCancellationRequested);
        Assert.False(tokens["new"].IsCancellationRequested);
        decodes["old"].SetResult(new WavClip([1], 44100, 1));
        Assert.False(prefetch.TryTake("new", out _));

        decodes["new"].SetException(new InvalidDataException("bad track"));
        Assert.Equal("bad track", Assert.Throws<InvalidDataException>(() => prefetch.TryTake("new", out _)).Message);
        Assert.Null(prefetch.Wanted);
    }

    [Fact]
    public void The_first_track_starts_at_once_and_fades_up_from_silence()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);

        Assert.Equal(MusicCatalog.Menu, director.Current);
        Assert.Equal(0, director.Fade);

        director.Advance(TimeSpan.FromSeconds(0.1));
        Assert.Equal(MusicCatalog.Menu, director.Started);
        Assert.InRange(director.Fade, 0.1, 0.3);

        director.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal(1, director.Fade);
        Assert.Null(director.Started);
    }

    [Fact]
    public void Asking_for_the_playing_track_again_does_nothing()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(1));

        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(0.1));

        Assert.False(director.IsChanging);
        Assert.Null(director.Started);
        Assert.Equal(1, director.Fade);
    }

    [Fact]
    public void Asking_back_the_playing_track_mid_change_rises_without_a_dip()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(1));

        director.Request(Third);
        director.Advance(TimeSpan.FromSeconds(0.1));
        var dipped = director.Fade;
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(0.1));

        Assert.False(director.IsChanging);
        Assert.Null(director.Started);
        Assert.True(director.Fade > dipped);
    }

    [Fact]
    public void A_track_name_the_catalog_lacks_throws_even_with_sound_off()
    {
        using var player = new MusicPlayer(null);

        Assert.Throws<ArgumentException>(() => player.Request("no_such_track"));
        player.Request(null);
    }

    [Fact]
    public void A_new_track_waits_for_the_old_one_to_fade_out()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(1));

        director.Request(Third);
        Assert.True(director.IsChanging);
        Assert.Equal(Second, director.Current);

        director.Advance(TimeSpan.FromSeconds(0.2));
        Assert.Equal(Second, director.Current);
        Assert.Null(director.Started);

        director.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal(Third, director.Current);
        Assert.Equal(Third, director.Started);
        Assert.Equal(0, director.Fade);
        Assert.False(director.IsChanging);
    }

    [Fact]
    public void Forgetting_cancels_the_decode_and_drops_the_file()
    {
        var token = CancellationToken.None;
        var prefetch = new TrackPrefetch((_, cancel) =>
        {
            token = cancel;
            return new TaskCompletionSource<WavClip>().Task;
        });

        prefetch.Want("menu");
        prefetch.Forget();
        Assert.True(token.IsCancellationRequested);
        Assert.Null(prefetch.Wanted);
    }

    [Fact]
    public void A_cancelled_decode_stops_between_chunks()
    {
        var file = MusicCatalog.AllFiles.MinBy(f => AudioPaths.ShippedPack().LengthOf(MusicPlayer.EntryOf(f)))!;
        using var cancel = new CancellationTokenSource();
        cancel.Cancel();
        Assert.ThrowsAny<OperationCanceledException>(() => OggDecoder.Decode(TrackBytes(file), file, cancel.Token));
    }

    [Fact]
    public void A_peek_costs_one_draw_however_often_it_is_asked_and_the_start_plays_what_was_peeked()
    {
        var track = TwoTakes[0];
        var plain = new MusicPicker(11, TakesOf);
        var peeking = new MusicPicker(11, TakesOf);

        for (var start = 0; start < 12; start++)
        {
            var peeked = peeking.Peek(track);
            Assert.Equal(peeked, peeking.Peek(track));
            var started = peeking.FileFor(track);
            Assert.Equal(peeked, started);
            Assert.Equal(plain.FileFor(track), started);
        }
    }

    [Fact]
    public void A_track_dropped_before_it_starts_keeps_its_draw_for_its_next_start()
    {
        var track = TwoTakes[0];
        var picker = new MusicPicker(5, TakesOf);
        var dropped = picker.Peek(track);

        Assert.Equal(dropped, picker.FileFor(track));
    }

    [Fact]
    public void The_upcoming_track_is_the_one_behind_the_fade_and_never_the_one_already_playing()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);
        Assert.Equal(MusicCatalog.Menu, director.Upcoming);
        director.Advance(TimeSpan.FromSeconds(1));
        Assert.Null(director.Upcoming);

        director.Request(Second);
        Assert.Equal(Second, director.Upcoming);

        // Asked back for the playing track before the fade ends: it fades back up, no start, nothing to decode.
        director.Request(MusicCatalog.Menu);
        Assert.Null(director.Upcoming);
        director.Advance(TimeSpan.FromSeconds(1));
        Assert.Null(director.Started);
    }

    [Fact]
    public void A_new_track_waits_at_silence_until_the_host_has_it_playing()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);
        director.Advance(TimeSpan.FromSeconds(1), trackReady: false);
        Assert.Equal(MusicCatalog.Menu, director.Started);
        director.Advance(TimeSpan.FromSeconds(3), trackReady: false);
        Assert.Equal(0, director.Fade);

        director.Advance(TimeSpan.FromSeconds(1 / MusicDirector.FadePerSecond / 2), trackReady: true);
        Assert.InRange(director.Fade, 0.4, 0.6);
    }

    [Fact]
    public void Volume_multiplies_the_setting_by_the_fade()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);
        director.Advance(TimeSpan.FromSeconds(5));

        Assert.Equal(1, director.Fade);
        Assert.Equal(0.6, director.VolumeFor(0.6), 6);
        Assert.Equal(0, director.VolumeFor(0));
    }

    [Fact]
    public void Requesting_nothing_stops_the_music()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);
        director.Advance(TimeSpan.FromSeconds(1));

        director.Request(null);
        Assert.Null(director.Current);
        Assert.Equal(0, director.Fade);
        Assert.Equal(0, director.VolumeFor(1));
    }

    [Fact]
    public void An_ended_track_finishes_once_and_asking_for_it_again_plays_it_from_the_start()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(1));
        director.MarkEnded();
        Assert.True(director.Finished);

        director.Request(Second);
        Assert.False(director.Finished);
        Assert.Equal(0, director.Fade);
        Assert.Equal(Second, director.Upcoming);

        director.Advance(TimeSpan.FromSeconds(0.1));
        Assert.Equal(Second, director.Started);
    }

    [Fact]
    public void After_an_ended_track_the_next_one_starts_without_a_fade_out()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.Advance(TimeSpan.FromSeconds(1));
        director.MarkEnded();

        director.Request(Third);
        Assert.False(director.Finished);
        Assert.False(director.IsChanging);
        director.Advance(TimeSpan.FromSeconds(0.1));
        Assert.Equal(Third, director.Started);
    }

    [Fact]
    public void A_stop_reported_during_a_change_or_before_the_start_is_not_an_end()
    {
        var director = new MusicDirector();
        director.Request(Second);
        director.MarkEnded();
        Assert.False(director.Finished);

        director.Advance(TimeSpan.FromSeconds(1));
        director.Request(Third);
        director.MarkEnded();
        Assert.False(director.Finished);
    }

    [Fact]
    public void A_silenced_director_fades_to_nothing_and_back_and_keeps_its_track()
    {
        var director = new MusicDirector();
        director.Request(MusicCatalog.Menu);
        director.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal(1, director.VolumeFor(1), 6);

        director.Silenced = true;
        director.Advance(TimeSpan.FromSeconds(1 / MusicDirector.FadePerSecond / 2));
        Assert.InRange(director.VolumeFor(1), 0.4, 0.6);
        director.Advance(TimeSpan.FromSeconds(1 / MusicDirector.FadePerSecond));
        Assert.Equal(0, director.VolumeFor(1), 6);
        Assert.Equal(MusicCatalog.Menu, director.Current);
        Assert.False(director.IsChanging);
        Assert.Null(director.Started);

        director.Silenced = false;
        director.Advance(TimeSpan.FromSeconds(1 / MusicDirector.FadePerSecond));
        Assert.Equal(1, director.VolumeFor(1), 6);
        Assert.Equal(MusicCatalog.Menu, director.Current);
    }

    [Fact]
    public void Every_shipped_cue_parses_from_the_pack()
    {
        var pack = AudioPaths.ShippedPack();
        var cues = pack.Names.Where(name => name.StartsWith(CueBank.Folder + "/", StringComparison.Ordinal)).ToList();
        Assert.NotEmpty(cues);
        Assert.All(cues, cue => Assert.NotEmpty(WavFile.Read(pack, cue).Pcm));
    }

    [Fact]
    public void A_bank_with_no_pack_is_silent_and_never_throws_on_play()
    {
        using var bank = new CueBank(audio: null);
        Assert.False(bank.IsAvailable);
        Assert.False(bank.Play("anything"));
    }
}
