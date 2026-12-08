#nullable enable

using Microsoft.Xna.Framework.Audio;

namespace GameAudioTemplate;

/// <summary>
/// The one answer to "is this the machine having no sound", shared by the sound bank and the
/// music. MonoGame throws <see cref="NoAudioHardwareException"/> when OpenAL finds no device or its
/// controller is already gone, and lets <see cref="DllNotFoundException"/> through as itself when
/// the OpenAL library is missing. Either way the game runs on in silence. Anything else, a bad cue
/// file included, is a fault and keeps its own handling.
/// </summary>
internal static class AudioDevice
{
    public static bool IsMissing(Exception ex)
    {
        ArgumentNullException.ThrowIfNull(ex);
        return ex is NoAudioHardwareException or DllNotFoundException;
    }
}
