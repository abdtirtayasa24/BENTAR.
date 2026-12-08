"""Gemini 3.8 TTS unary Interactions REST API. Standard library only."""
import base64
import json
import time
import urllib.request
import urllib.error

ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta/interactions'

class TTSError(RuntimeError):
    pass


class TTSUnavailable(TTSError):
    """A transient provider failure is eligible for an explicitly enabled fallback."""


def payload(model, voice, transcript, style):
    return {
        'model': model,
        'input': [{'type': 'user_input', 'content': [{
            'type': 'text', 'text': transcript,
            'annotations': [{'type': 'speech_metadata', 'style': style}]
        }]}],
        'response_format': {'type': 'audio'},
        'generation_config': {'speech_config': [{'voice': voice}]},
    }


def extract_audio(response):
    if response.get('status') in ('failed', 'cancelled', 'incomplete', 'requires_action'):
        raise TTSError('Gemini interaction did not complete successfully.')
    parts = [p for s in response.get('steps', []) if s.get('type') == 'model_output'
             for p in s.get('content', []) if p.get('type') == 'audio' and p.get('data')]
    if len(parts) != 1:
        raise TTSError(f'Expected one audio part, got {len(parts)}; inspect provider response locally.')
    try:
        return base64.b64decode(parts[0]['data'], validate=True)
    except (ValueError, TypeError) as exc:
        raise TTSError('Invalid audio base64.') from exc


class GeminiTTS:
    def __init__(self, api_key, max_requests=12, timeout=120):
        self.api_key = api_key
        self.max_requests = max_requests
        self.timeout = timeout
        self.requests = 0

    def generate(self, body):
        if not self.api_key:
            raise TTSError('Missing GEMINI_API_KEY. Set it in the environment or repository .env.')
        for attempt in range(3):
            if self.requests >= self.max_requests:
                raise TTSError('Request budget exhausted. Cached turns are retained; rerun to resume with a new budget.')
            self.requests += 1
            request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode('utf-8'),
                headers={'Content-Type': 'application/json', 'x-goog-api-key': self.api_key}, method='POST')
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    return extract_audio(json.load(response))
            except urllib.error.HTTPError as exc:
                if exc.code == 429:
                    raise TTSUnavailable('Gemini HTTP 429: quota/rate limit.') from None
                if exc.code not in (500, 502, 503, 504):
                    raise TTSError(f'Gemini HTTP {exc.code}. Check key, model availability, billing, or request schema.') from None
                if attempt == 2:
                    raise TTSUnavailable(f'Gemini HTTP {exc.code} after bounded retries.') from None
            except (urllib.error.URLError, TimeoutError):
                if attempt == 2:
                    raise TTSUnavailable('Gemini network error after bounded retries.') from None
            time.sleep(2 ** attempt)
        raise TTSError('Gemini request failed.')
