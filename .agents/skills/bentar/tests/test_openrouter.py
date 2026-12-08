import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
from check_voice import check
from generate_speech import WORKSPACE, alternate_registry, audition, cache_key, generate_with_fallback, main, read_json, request_for
from providers.gemini_tts import GeminiTTS, TTSError, TTSUnavailable
from providers.openrouter_tts import OpenRouterTTS
from voice_audio import decode_wav, mock_audio


class OpenRouterTests(unittest.TestCase):
    def setUp(self):
        self.registry = read_json(ROOT / 'voices.json')
        self.dialogue = read_json(ROOT / 'examples/dialogue.json')
        self.dialogue['turns'] = self.dialogue['turns'][:2]
        self.voices = {'tir': 'bram', 'nol': 'gareth'}
        self.alternate = alternate_registry(self.dialogue, self.registry, self.voices)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_map_is_explicit_and_separate(self):
        self.assertEqual(self.registry['characters']['tir']['voice'], 'Fenrir')
        self.assertEqual(self.alternate['characters']['tir']['voice'], 'bram')
        self.assertNotEqual(self.alternate['characters']['tir']['identity'], 'TIR/v1')
        for invalid in ({'tir': 'bram'}, {'tir': 'Fenrir', 'nol': 'gareth'}, {'tir': 'bram', 'nol': 'bram'}):
            with self.assertRaises(ValueError):
                alternate_registry(self.dialogue, self.registry, invalid)

    def test_openrouter_delivery_tags_do_not_change_the_transcript(self):
        for speaker, voice, tag in (('tir', 'bram', 'slightly curious'), ('nol', 'gareth', 'matter-of-fact')):
            turn = {'speaker': speaker, 'text': 'Caption.', 'spoken_text': 'Bentar dulu.'}
            body = request_for(turn, self.alternate)
            self.assertEqual(body['input'], f'[{tag}] Bentar dulu.')
            self.assertEqual(body['voice'], voice)
            self.assertEqual(turn['spoken_text'], 'Bentar dulu.')
            unstyled = dict(body, input=turn['spoken_text'])
            self.assertNotEqual(cache_key(body, turn, self.alternate), cache_key(unstyled, turn, self.alternate))
        skeptical = {'speaker': 'tir', 'text': 'Yakin?', 'emotion': 'skeptical'}
        self.assertEqual(request_for(skeptical, self.alternate)['input'], '[slightly suspicious] Yakin?')

    def test_full_cast_audition_sends_indonesian_and_each_neutral_style(self):
        dialogue = audition(self.registry)
        voices = {'tir': 'bram', 'nol': 'weston', 'koma': 'nadine', 'rusuh': 'gareth'}
        alternate = alternate_registry(dialogue, self.registry, voices)
        tags = {'tir': 'slightly curious', 'nol': 'matter-of-fact', 'koma': 'gentle', 'rusuh': 'playful'}
        for turn in dialogue['turns']:
            speaker = turn['speaker']
            with self.subTest(speaker=speaker):
                body = request_for(turn, alternate)
                self.assertEqual(body, {
                    'model': 'heygen/heygen-voice-1-turbo:free',
                    'input': f'[{tags[speaker]}] {turn["text"]}',
                    'voice': voices[speaker],
                    'provider': {'options': {'heygen': {'language': 'id'}}},
                    'response_format': 'pcm',
                })
                old_body = {key: value for key, value in body.items() if key != 'provider'}
                self.assertNotEqual(cache_key(body, turn, alternate), cache_key(old_body, turn, alternate))
        self.assertNotIn('provider', request_for(dialogue['turns'][0], self.registry))

    def test_rate_limit_triggers_whole_alternate_take_and_keeps_cache(self):
        class Gemini:
            requests = 0

            def generate(self, payload):
                self.requests += 1
                if self.requests == 2:
                    raise TTSUnavailable('quota')
                return mock_audio('Gemini tone')

        alt = Mock()
        alt.requests = 2
        alt.generate.side_effect = lambda body: mock_audio(body['input'])
        with patch('generate_speech.OpenRouterTTS', return_value=alt) as create:
            generate_with_fallback(self.dialogue, self.registry, self.folder / 'out',
                                   self.folder / 'gemini', Gemini(), self.alternate,
                                   self.folder / 'openrouter', 'test-key', 4)
        create.assert_called_once_with('test-key', 2)
        timeline = read_json(self.folder / 'out/timeline.json')
        self.assertEqual(timeline['provider'], 'openrouter')
        self.assertEqual(timeline['api_requests'], 4)
        self.assertEqual([t['voice'] for t in timeline['turns']], ['bram', 'gareth'])
        self.assertEqual([t['spoken_text'] for t in timeline['turns']],
                         [t.get('spoken_text', t['text']) for t in self.dialogue['turns']])
        self.assertEqual(len(list((self.folder / 'gemini').glob('*.wav'))), 1)
        self.assertEqual(len(list((self.folder / 'openrouter').glob('*.wav'))), 2)
        with self.assertRaisesRegex(AssertionError, 'Alternate'):
            check(self.folder / 'out')
        check(self.folder / 'out', allow_alternate=True)

    def test_fallback_does_not_start_if_budget_cannot_cover_the_take(self):
        primary = Mock(requests=1)
        primary.generate.side_effect = TTSUnavailable('quota')
        with patch('generate_speech.OpenRouterTTS') as create, self.assertRaisesRegex(TTSError, 'budget'):
            generate_with_fallback(self.dialogue, self.registry, self.folder / 'out',
                                   self.folder / 'gemini', primary, self.alternate,
                                   self.folder / 'openrouter', 'test-key', 2)
        create.assert_not_called()
        self.assertFalse((self.folder / 'out').exists())

    def test_successful_gemini_does_not_use_openrouter(self):
        primary = Mock(requests=2)
        primary.generate.side_effect = lambda body: mock_audio('Gemini voice stub')
        with patch('generate_speech.OpenRouterTTS') as create:
            generate_with_fallback(self.dialogue, self.registry, self.folder / 'out',
                                   self.folder / 'gemini', primary, self.alternate,
                                   self.folder / 'openrouter', '', 12)
        create.assert_not_called()
        timeline = read_json(self.folder / 'out/timeline.json')
        self.assertEqual(timeline['provider'], 'gemini')
        self.assertEqual(timeline['voice_status'], 'approved')
        for turn in timeline['turns']:
            self.assertEqual(turn['voice_reference'], f'voice-references/gemini/{turn["speaker"]}-reference.wav')
        check(self.folder / 'out')

    def test_openrouter_rejects_paid_model_without_requests(self):
        client = OpenRouterTTS('test-key', 1)
        with self.assertRaisesRegex(TTSError, 'free HeyGen'):
            client.generate({'model': 'heygen/heygen-voice-1-turbo', 'response_format': 'pcm'})
        self.assertEqual(client.requests, 0)

    def test_auth_error_does_not_trigger_fallback(self):
        with patch('generate_speech.OpenRouterTTS') as create, patch(
            'urllib.request.urlopen', side_effect=urllib.error.HTTPError('', 401, 'auth', None, None)
        ), self.assertRaisesRegex(TTSError, '401'):
            generate_with_fallback(self.dialogue, self.registry, self.folder / 'out',
                                   self.folder / 'gemini', GeminiTTS('test-key'), self.alternate,
                                   self.folder / 'openrouter', 'test-key', 12)
        create.assert_not_called()

    def test_approved_archives_match_the_auditions(self):
        for provider in ('gemini', 'openrouter'):
            folder = WORKSPACE / 'voice-references' / provider
            timeline = read_json(folder / 'timeline.json')
            snapshot = read_json(folder / 'voices.snapshot.json')
            registry = self.registry if provider == 'gemini' else read_json(folder / 'voices.approved.json')
            self.assertEqual(registry['provider'], provider)
            self.assertEqual(registry['model'], timeline['model'])
            for turn in timeline['turns']:
                speaker = turn['speaker']
                self.assertEqual(registry['characters'][speaker]['voice'], turn['voice'])
                self.assertEqual(request_for(turn, registry), request_for(turn, snapshot))
                wav = (folder / f'{speaker}-reference.wav').read_bytes()
                self.assertEqual(hashlib.sha256(wav).hexdigest(), turn['sha256'])

    def test_approved_selection_and_fallback_need_no_voice_map(self):
        for mode in ('--openrouter', '--openrouter-fallback'):
            with self.subTest(mode=mode):
                output = self.folder / mode[2:]
                argv = ['generate_speech', '--audition', '--output', str(output), '--cache',
                        str(self.folder / 'cache'), mode]
                primary = Mock(requests=1)
                primary.generate.side_effect = TTSUnavailable('quota')
                provider = Mock(requests=0)
                provider.generate.return_value = mock_audio('OpenRouter voice stub')
                with patch.object(sys, 'argv', argv), patch('generate_speech.get_key', return_value='test-key'), \
                     patch('generate_speech.GeminiTTS', return_value=primary), \
                     patch('generate_speech.OpenRouterTTS', return_value=provider):
                    self.assertEqual(main(), 0)
                check(output)
                timeline = read_json(output / 'timeline.json')
                self.assertEqual(timeline['voice_status'], 'approved')
                self.assertEqual([t['voice'] for t in timeline['turns']], ['bram', 'weston', 'nadine', 'gareth'])
                for turn in timeline['turns']:
                    self.assertEqual(turn['voice_reference'], f'voice-references/openrouter/{turn["speaker"]}-reference.wav')
        timeline['turns'][0]['voice'] = 'gareth'
        (output / 'timeline.json').write_text(json.dumps(timeline), encoding='utf-8')
        with self.assertRaisesRegex(AssertionError, 'approved OpenRouter'):
            check(output)

    def test_preview_dry_run_is_network_free(self):
        profile = self.folder / 'voices.json'
        profile.write_text(json.dumps(self.voices), encoding='utf-8')
        dialogue = self.folder / 'dialogue.json'
        dialogue.write_text(json.dumps(self.dialogue), encoding='utf-8')
        argv = ['generate_speech', '--dialogue', str(dialogue), '--output', str(self.folder / 'out'),
                '--openrouter-preview', str(profile), '--dry-run']
        stdout = io.StringIO()
        with patch.object(sys, 'argv', argv), contextlib.redirect_stdout(stdout), patch('generate_speech.get_key') as key:
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(stdout.getvalue())['model'], 'heygen/heygen-voice-1-turbo:free')
        key.assert_not_called()

    @unittest.skipUnless(shutil.which('ffmpeg'), 'FFmpeg is required for real PCM resampling')
    def test_adapter_requests_free_pcm_and_converts_to_canonical_wav(self):
        remote = Mock()
        remote.headers.get_content_type.return_value = 'audio/pcm'
        remote.read.return_value = b'\x00\x08' * 4410
        client = OpenRouterTTS('test-key', 1)
        body = request_for({'speaker': 'tir', 'text': 'Bentar dulu.'}, self.alternate)
        with patch.object(client, 'open', return_value=contextlib.nullcontext(remote)) as request:
            samples = decode_wav(client.generate(body))
        self.assertEqual(len(samples), 2400)
        self.assertGreater(max(samples), 100)
        sent = request.call_args.args[0]
        self.assertEqual(sent.full_url, 'https://openrouter.ai/api/v1/audio/speech')
        self.assertEqual(sent.get_header('Authorization'), 'Bearer test-key')
        self.assertEqual(json.loads(sent.data), body)
        with self.assertRaisesRegex(TTSError, 'budget'):
            client.generate(body)
