import copy
import json
from pathlib import Path
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'scripts'))
from check_cinematic import load_rigs, validate_shots  # noqa: E402


class CinematicTests(unittest.TestCase):
    def setUp(self):
        self.rigs = load_rigs(SKILL)
        path = SKILL / 'examples/2.5d-proof/shots.json'
        self.plan = json.loads(path.read_text(encoding='utf-8'))

    def test_all_legacy_sources_are_locked_and_rigs_are_approved(self):
        self.assertEqual(set(self.rigs['actors']), {'tir', 'nol', 'koma', 'rusuh'})
        self.assertEqual(self.rigs['status'], 'approved')
        self.assertIn('glasses', self.rigs['actors']['tir']['head_layers'])
        self.assertIn('shadow', self.rigs['actors']['koma']['source_layers'])
        self.assertNotIn('legs', self.rigs['actors']['koma']['joints'])

    def test_proof_is_frame_exact_and_silent(self):
        validate_shots(self.plan, self.rigs)
        self.assertEqual(self.plan['speech'], 'silent')
        self.assertTrue(12 <= self.plan['duration_s'] <= 18)

    def test_rejects_gaps_out_of_shot_cues_and_unknown_actors(self):
        for field, value in [('start_s', 0.1), ('actors', ['missing']), ('audio_cue_ids', ['bad'])]:
            plan = copy.deepcopy(self.plan)
            plan['shots'][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_shots(plan, self.rigs)
        for change in ({'at_s': 0.01}, {'duration_s': 50}, {'turn_id': 'fake'}, {'action': 'fake'}):
            plan = copy.deepcopy(self.plan)
            plan['shots'][0]['action_cues'][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_shots(plan, self.rigs)

    def test_press_requires_contact_inside_its_action_window(self):
        for contact in (None, {'prop':'button', 'actor':'rusuh', 'contact':'left', 'at_s':2.2}):
            plan = copy.deepcopy(self.plan)
            plan['shots'][1]['prop_interaction'] = contact
            with self.subTest(contact=contact), self.assertRaises(ValueError):
                validate_shots(plan, self.rigs)

    def test_measured_voice_uses_samples_and_preserves_the_full_wav(self):
        plan = copy.deepcopy(self.plan)
        plan['speech'] = 'measured'
        plan['shots'][0]['action_cues'][0]['turn_id'] = 'tir01'
        timeline = {'sample_rate': 24000, 'total_samples': 360000, 'turns': [
            {'id': 'tir01', 'speaker': 'tir', 'start_sample': 9600, 'end_sample': 48000},
        ]}
        validate_shots(plan, self.rigs, timeline)
        timeline['turns'][0]['speaker'] = 'rusuh'
        with self.assertRaisesRegex(ValueError, 'measured speaker/turn'):
            validate_shots(plan, self.rigs, timeline)
        timeline['total_samples'] += 1
        with self.assertRaisesRegex(ValueError, 'complete measured voice package'):
            validate_shots(plan, self.rigs, timeline)

    def test_production_requires_approved_rig_status(self):
        validate_shots(self.plan, self.rigs, production=True)
        unapproved = {**self.rigs, 'status': 'preview-only'}
        with self.assertRaisesRegex(ValueError, 'preview-only'):
            validate_shots(self.plan, unapproved, production=True)
