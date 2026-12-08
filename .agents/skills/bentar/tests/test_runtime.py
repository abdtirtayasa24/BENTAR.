import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'scripts'))
import generate_speech as speech

class RuntimeTests(unittest.TestCase):
    def test_workspace_resolution(self):
        self.assertEqual(speech.WORKSPACE, SKILL.parents[2])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(speech.workspace_root(root / '.agents/skills/bentar'), root)
            self.assertEqual(speech.workspace_root(root / 'standalone'), Path.cwd().resolve())

    def test_env_is_workspace_level_and_shell_wins(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            root = Path(tmp)
            (root / '.env').write_text('GEMINI_API_KEY=fixture-not-a-key\n')
            with patch.object(speech, 'WORKSPACE', root):
                self.assertEqual(speech.get_key(), 'fixture-not-a-key')
                os.environ['GEMINI_API_KEY'] = 'shell-fixture'
                self.assertEqual(speech.get_key(), 'shell-fixture')
