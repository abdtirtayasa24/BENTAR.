"""PCM WAV utilities; gain staging and timing in integer sample frames."""
import array
import io
import math
import sys
import wave

RATE = 24000


def decode_wav(data):
    with wave.open(io.BytesIO(data), 'rb') as src:
        if (src.getframerate(), src.getnchannels(), src.getsampwidth(), src.getcomptype()) != (RATE, 1, 2, 'NONE'):
            raise ValueError('Expected 24 kHz mono PCM16 WAV; no implicit format conversion.')
        count = src.getnframes()
        raw = src.readframes(count)
        if count == 0 or len(raw) != count * 2:
            raise ValueError('Empty or truncated audio.')
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    return samples


def wav_bytes(samples):
    samples = array.array('h', samples)
    if sys.byteorder != 'little': samples.byteswap()
    out = io.BytesIO()
    with wave.open(out, 'wb') as dst:
        dst.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        dst.writeframes(samples.tobytes())
    return out.getvalue()


def silence(ms):
    return array.array('h', [0]) * round(ms * RATE / 1000)


def normalize(samples, config):
    peak = max(abs(x) for x in samples)
    rms = math.sqrt(sum(x*x for x in samples) / len(samples))
    if peak == 0 or rms < 1:
        raise ValueError('Silent audio; inspect or regenerate.')
    gain = min(32767 * 10**(config['target_rms_dbfs']/20) / rms,
               32767 * 10**(config['peak_ceiling_dbfs']/20) / peak,
               10**(config['max_gain_db']/20))
    return array.array('h', (max(-32768, min(32767, round(x*gain))) for x in samples))


def envelope(samples, fps=30):
    # Amplitude-based mouth openness, not linguistic/phoneme alignment.
    values = []
    for start in range(0, len(samples), RATE // fps):
        frame = samples[start:start+RATE//fps]
        rms = math.sqrt(sum(x*x for x in frame) / len(frame)) / 32768
        values.append(round(min(1, max(0, (rms-.008)/.14)), 3))
    return values


def mock_audio(text):
    # TEST ONLY: quiet tone, never presented as speech.
    n = max(RATE//2, round(len(text.split()) * .30 * RATE))
    return wav_bytes(array.array('h', (round(1800*math.sin(2*math.pi*220*i/RATE)) for i in range(n))))
