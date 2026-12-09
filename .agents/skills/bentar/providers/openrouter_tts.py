"""OpenRouter Speech API for free HeyGen and explicitly selected Gemini TTS."""
import array
from http.client import HTTPException
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave

from providers.gemini_tts import TTSError
from voice_audio import RATE, decode_wav, wav_bytes

ENDPOINT = 'https://openrouter.ai/api/v1/audio/speech'
HEYGEN_MODEL = 'heygen/heygen-voice-1-turbo:free'
GEMINI_MODEL = 'google/gemini-3.8-flash-tts'
RESPONSE_FORMATS = {HEYGEN_MODEL: 'pcm', GEMINI_MODEL: 'wav'}
VOICES = frozenset('nadine tabitha bram gareth noelle meredith sabrina lucian weston vincent'.split())
MAX_AUDIO_BYTES = 8 * 1024 * 1024

# Approximate the approved acting notes with HeyGen's supported tags, not Gemini prompts.
DELIVERY_TAGS = {
    'tir': {'neutral': 'slightly curious', 'skeptical': 'slightly suspicious',
            'excited': 'slightly excited', 'reflective': 'thoughtful'},
    'nol': {'neutral': 'matter-of-fact', 'skeptical': 'matter-of-fact',
            'excited': 'slightly excited', 'reflective': 'calm'},
    'koma': {'neutral': 'gentle', 'skeptical': 'slightly curious',
             'excited': 'slightly excited', 'reflective': 'thoughtful'},
    'rusuh': {'neutral': 'playful', 'skeptical': 'slightly sarcastic',
              'excited': 'surprised', 'reflective': 'sincere'},
}


def payload(voice, transcript, delivery_tag=None):
    text = f'[{delivery_tag}] {transcript}' if delivery_tag else transcript
    return {
        'model': HEYGEN_MODEL, 'input': text, 'voice': voice,
        'provider': {'options': {'heygen': {'language': 'id'}}},
        'response_format': RESPONSE_FORMATS[HEYGEN_MODEL],
    }


def gemini_payload(voice, transcript, style):
    return {
        'model': GEMINI_MODEL, 'input': transcript, 'voice': voice,
        'instructions': style, 'response_format': RESPONSE_FORMATS[GEMINI_MODEL],
    }


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class OpenRouterTTS:
    def __init__(self, api_key, max_requests=12, timeout=120):
        self.api_key = api_key
        self.max_requests = max_requests
        self.timeout = timeout
        self.requests = 0
        self.open = urllib.request.build_opener(NoRedirect()).open

    def generate(self, body):
        audio_format = RESPONSE_FORMATS.get(body.get('model'))
        if not audio_format or body.get('response_format') != audio_format:
            raise TTSError('OpenRouter requires the free HeyGen model with PCM or Gemini 3.8 Flash TTS with WAV.')
        if not self.api_key:
            raise TTSError('Missing OPENROUTER_API_KEY. Set it in the environment or workspace .env.')
        if self.requests >= self.max_requests:
            raise TTSError('OpenRouter request budget exhausted. Cached turns are retained.')
        ffmpeg = shutil.which('ffmpeg') if audio_format == 'pcm' else None
        if audio_format == 'pcm' and not ffmpeg:
            raise TTSError('FFmpeg is required to convert OpenRouter PCM to the episode audio format.')
        media_type = f'audio/{audio_format}'
        allowed_types = (media_type, 'audio/x-wav') if audio_format == 'wav' else (media_type,)
        request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode('utf-8'),
            headers={'Content-Type': 'application/json', 'Accept': media_type,
                     'Authorization': 'Bearer ' + self.api_key}, method='POST')
        self.requests += 1
        try:
            with self.open(request, timeout=self.timeout) as response:
                if response.headers.get_content_type() not in allowed_types:
                    raise TTSError(f'Expected {media_type} from OpenRouter.')
                audio = response.read(MAX_AUDIO_BYTES + 1)
        except urllib.error.HTTPError as exc:
            raise TTSError(f'OpenRouter HTTP {exc.code}; no further fallback.') from None
        except (urllib.error.URLError, TimeoutError, HTTPException):
            raise TTSError('OpenRouter network error; no further fallback.') from None
        if not audio or len(audio) > MAX_AUDIO_BYTES:
            raise TTSError('OpenRouter returned empty or oversized audio.')
        if audio_format == 'wav':
            try:
                decode_wav(audio)
            except (ValueError, EOFError, wave.Error):
                raise TTSError('OpenRouter returned an invalid 24 kHz mono PCM16 WAV.') from None
            return audio
        if len(audio) % 2:
            raise TTSError('OpenRouter returned incomplete PCM.')
        try:
            raw = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-f', 's16le',
                '-ar', '44100', '-ac', '1', '-i', 'pipe:0', '-ar', str(RATE), '-ac', '1',
                '-f', 's16le', 'pipe:1'], input=audio, capture_output=True, timeout=30, check=True).stdout
        except (subprocess.SubprocessError, OSError):
            raise TTSError('FFmpeg could not convert OpenRouter PCM.') from None
        if not raw:
            raise TTSError('OpenRouter PCM conversion yielded no audio.')
        samples = array.array('h')
        samples.frombytes(raw)
        if sys.byteorder != 'little':
            samples.byteswap()
        return wav_bytes(samples)
