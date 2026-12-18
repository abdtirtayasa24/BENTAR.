import contextlib
import hashlib
import io
import json
import os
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

GEMINI_MODEL = 'google/gemini-3.8-flash-tts'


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
        registry_path = Path('voice-references/openrouter/voices.approved.json')
        (self.folder / registry_path).parent.mkdir(parents=True)
        shutil.copyfile(WORKSPACE / registry_path, self.folder / registry_path)
        self.enterContext(patch('generate_speech.WORKSPACE', self.folder))
        self.enterContext(patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': ''}))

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

    def test_gemini_model_from_dotenv_reuses_every_profile_and_style(self):
        (self.folder / '.env').write_text(f'OPENROUTER_TTS_MODEL="{GEMINI_MODEL}"\n', encoding='utf-8')
        dialogue = audition(self.registry)
        for turn in dialogue['turns']:
            turn.update(emotion='skeptical', spoken_text='Nggak gitu.')
        script = self.folder / 'dialogue.json'
        script.write_text(json.dumps(dialogue), encoding='utf-8')
        output = self.folder / 'out'
        argv = ['generate_speech', '--dialogue', str(script), '--output', str(output), '--openrouter']
        provider = Mock(requests=4)
        provider.generate.return_value = mock_audio('OpenRouter Gemini voice stub')
        with patch.object(sys, 'argv', argv), patch('generate_speech.OpenRouterTTS', return_value=provider), \
             patch('generate_speech.GeminiTTS') as primary:
            self.assertEqual(main(), 0)
        primary.assert_not_called()
        snapshot = read_json(output / 'voices.snapshot.json')
        self.assertEqual(snapshot, dict(self.registry, provider='openrouter', model=GEMINI_MODEL, status='alternate'))
        for turn, call in zip(dialogue['turns'], provider.generate.call_args_list, strict=True):
            native = request_for(turn, self.registry)
            text = native['input'][0]['content'][0]
            body = call.args[0]
            self.assertEqual(body, {
                'model': GEMINI_MODEL, 'input': turn['spoken_text'], 'response_format': 'wav',
                'voice': native['generation_config']['speech_config'][0]['voice'],
                'instructions': text['annotations'][0]['style'],
            })
            self.assertNotEqual(cache_key(native, turn, self.registry), cache_key(body, turn, snapshot))
        timeline = read_json(output / 'timeline.json')
        self.assertEqual((timeline['provider'], timeline['model'], timeline['voice_status']),
                         ('openrouter', GEMINI_MODEL, 'alternate'))
        self.assertTrue(all('voice_reference' not in turn for turn in timeline['turns']))
        with self.assertRaisesRegex(AssertionError, 'Alternate'):
            check(output)
        check(output, allow_alternate=True)

    def test_gemini_listening_approval_is_bound_to_episode_speaker_and_reference(self):
        from generate_speech import openrouter_registry

        script = {'episode_id': 'solo', 'turns': [audition(self.registry)['turns'][-1]]}
        folder = self.folder / 'voice-references/openrouter-gemini/solo'
        folder.mkdir(parents=True)
        reference = folder / 'rusuh-reference.wav'
        reference.write_bytes(mock_audio('test-only audition reference'))
        (folder / 'approval.json').write_text(json.dumps({
            'version': 1, 'episode_id': 'solo', 'owner': 'Abdul F. Tirtayasa',
            'provider': 'openrouter', 'model': GEMINI_MODEL,
            'base_registry_sha256': hashlib.sha256((ROOT / 'voices.json').read_bytes()).hexdigest(),
            'references': {'rusuh': hashlib.sha256(reference.read_bytes()).hexdigest()},
        }), encoding='utf-8')
        dialogue = self.folder / 'solo.json'
        dialogue.write_text(json.dumps(script), encoding='utf-8')
        out = self.folder / 'out'
        argv = ['generate_speech', '--dialogue', str(dialogue), '--output', str(out), '--openrouter']
        client = Mock(requests=1)
        client.generate.return_value = mock_audio('test-only provider response')
        with patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': GEMINI_MODEL}):
            with patch.object(sys, 'argv', argv), patch('generate_speech.OpenRouterTTS', return_value=client):
                self.assertEqual(main(), 0)
            check(out)
            turn = read_json(out / 'timeline.json')['turns'][0]
            self.assertEqual(turn['voice_reference'], 'voice-references/openrouter-gemini/solo/rusuh-reference.wav')
            for unapproved in (dict(script, episode_id='another'),
                               dict(script, turns=audition(self.registry)['turns'])):
                self.assertEqual(openrouter_registry(unapproved, self.registry, None)['status'], 'alternate')
            reference.write_bytes(b'not the reviewed recording')
            with self.assertRaisesRegex(ValueError, 'reference'):
                openrouter_registry(script, self.registry, None)

    def test_openrouter_gemini_workspace_approval_applies_to_new_episodes(self):
        from generate_speech import openrouter_registry

        script = dict(audition(self.registry), episode_id='new-episode')
        references = self.folder / 'voice-references/openrouter-gemini'
        references.mkdir()
        record = {
            'version': 1, 'scope': 'workspace', 'owner': 'Abdul F. Tirtayasa',
            'provider': 'openrouter', 'model': GEMINI_MODEL,
            'base_registry_sha256': hashlib.sha256((ROOT / 'voices.json').read_bytes()).hexdigest(),
            'references': {},
        }
        for turn in script['turns']:
            speaker = turn['speaker']
            audio = mock_audio(speaker)
            (references / f'{speaker}-reference.wav').write_bytes(audio)
            record['references'][speaker] = hashlib.sha256(audio).hexdigest()
        approval = references / 'approval.json'
        approval.write_text(json.dumps(record), encoding='utf-8')
        dialogue = self.folder / 'new-episode.json'
        dialogue.write_text(json.dumps(script), encoding='utf-8')
        output = self.folder / 'out'
        argv = ['generate_speech', '--dialogue', str(dialogue), '--output', str(output), '--openrouter']
        client = Mock(requests=4, **{'generate.return_value': mock_audio('test-only provider response')})
        with patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': GEMINI_MODEL}):
            with patch.object(sys, 'argv', argv), patch('generate_speech.OpenRouterTTS', return_value=client):
                self.assertEqual(main(), 0)
            check(output)
            timeline = read_json(output / 'timeline.json')
            self.assertEqual(timeline['voice_status'], 'approved')
            self.assertEqual([t['voice'] for t in timeline['turns']], ['Fenrir', 'Charon', 'Sulafat', 'Puck'])
            for t in timeline['turns']:
                self.assertEqual(t['voice_reference'], f'voice-references/openrouter-gemini/{t["speaker"]}-reference.wav')
            changed = dict(self.registry, global_style='Unapproved delivery change')
            self.assertEqual(openrouter_registry(script, changed, None)['status'], 'alternate')
            del record['references']['rusuh']
            approval.write_text(json.dumps(record), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'full cast'):
                openrouter_registry(script, self.registry, None)

    def test_gemini_fallback_dry_run_uses_environment_over_dotenv(self):
        (self.folder / '.env').write_text('OPENROUTER_TTS_MODEL=heygen/heygen-voice-1-turbo:free\n', encoding='utf-8')
        argv = ['generate_speech', '--audition', '--output', str(self.folder / 'out'), '--openrouter-fallback', '--dry-run']
        stdout = io.StringIO()
        with patch.object(sys, 'argv', argv), contextlib.redirect_stdout(stdout), \
             patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': GEMINI_MODEL}), \
             patch('generate_speech.GeminiTTS') as primary, patch('generate_speech.OpenRouterTTS') as router:
            self.assertEqual(main(), 0)
        primary.assert_not_called()
        router.assert_not_called()
        report = json.loads(stdout.getvalue())
        self.assertEqual(report['provider'], 'gemini')
        self.assertEqual(report['fallback']['model'], GEMINI_MODEL)
        self.assertEqual(report['requests_sent'], 0)

    def test_gemini_fallback_after_quota_renders_an_entire_openrouter_take(self):
        output = self.folder / 'out'
        argv = ['generate_speech', '--audition', '--output', str(output), '--openrouter-fallback',
                '--max-requests', '6']
        primary = Mock(requests=2)
        primary.generate.side_effect = [mock_audio('Native Gemini tone'), TTSUnavailable('Gemini HTTP 429')]
        router = Mock(requests=4)
        router.generate.return_value = mock_audio('OpenRouter Gemini tone')
        with patch.object(sys, 'argv', argv), patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': GEMINI_MODEL}), \
             patch('generate_speech.get_key', return_value='test-key'), \
             patch('generate_speech.GeminiTTS', return_value=primary), \
             patch('generate_speech.OpenRouterTTS', return_value=router) as create:
            self.assertEqual(main(), 0)
        create.assert_called_once_with('test-key', 4)
        bodies = [call.args[0] for call in router.generate.call_args_list]
        self.assertEqual([body['voice'] for body in bodies], ['Fenrir', 'Charon', 'Sulafat', 'Puck'])
        self.assertTrue(all(body['model'] == GEMINI_MODEL for body in bodies))
        timeline = read_json(output / 'timeline.json')
        self.assertEqual(timeline['cache_hits'], 0)
        self.assertEqual(timeline['primary_api_requests'], 2)
        self.assertEqual(timeline['api_requests'], 6)
        self.assertEqual(len(list((self.folder / '.cache/bentar/gemini').glob('*.wav'))), 1)
        check(output, allow_alternate=True)

    def test_openrouter_rejects_invalid_models_and_gemini_voice_maps(self):
        for model, mode, message in (
            ('unrecognized/model', ['--openrouter'], 'OPENROUTER_TTS_MODEL'),
            (GEMINI_MODEL, ['--openrouter-preview', 'voices.json'], 'voice maps'),
            (GEMINI_MODEL, ['--openrouter-fallback', 'voices.json'], 'voice maps'),
        ):
            with self.subTest(model=model, mode=mode):
                argv = ['generate_speech', '--audition', '--output', str(self.folder / 'out'), *mode]
                stderr = io.StringIO()
                with patch.object(sys, 'argv', argv), contextlib.redirect_stderr(stderr), \
                     patch.dict(os.environ, {'OPENROUTER_TTS_MODEL': model}), \
                     patch('generate_speech.OpenRouterTTS') as router:
                    self.assertEqual(main(), 1)
                router.assert_not_called()
                self.assertIn(message, stderr.getvalue())

    def test_adapter_requests_gemini_wav_without_ffmpeg_and_validates_audio(self):
        remote = Mock()
        remote.headers.get_content_type.return_value = 'audio/wav'
        wav = mock_audio('OpenRouter Gemini voice stub')
        remote.read.side_effect = [wav, b'not a WAV']
        client = OpenRouterTTS('test-key', 2)
        body = {'model': GEMINI_MODEL, 'input': 'Bentar dulu.', 'voice': 'Fenrir',
                'instructions': 'Relaxed and curious.', 'response_format': 'wav'}
        with patch.object(client, 'open', return_value=contextlib.nullcontext(remote)) as request, \
             patch('providers.openrouter_tts.shutil.which') as ffmpeg:
            self.assertEqual(client.generate(body), wav)
            sent = request.call_args.args[0]
            self.assertEqual(sent.get_header('Accept'), 'audio/wav')
            self.assertEqual(json.loads(sent.data), body)
            with self.assertRaisesRegex(TTSError, 'WAV'):
                client.generate(body)
        ffmpeg.assert_not_called()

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
