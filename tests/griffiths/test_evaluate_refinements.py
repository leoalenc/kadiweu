"""Exercise interpreter selection without needing private dictionary data."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "src/griffiths/evaluate_refinements.sh"


class InterpreterSelection(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.env = os.environ.copy()
        self.env.pop('PYTHON', None)
        for key in ('SEGMENTS', 'REVIEWED', 'PILOT_PROPOSALS', 'PILOT_REFERENCE'):
            self.env['GRIFFITHS_' + key] = str(SCRIPT)

    def evaluate(self):
        return subprocess.run(['bash', str(SCRIPT)], cwd=self.root, env=self.env,
                              capture_output=True, text=True)

    def executable(self, name, code):
        path = self.root / name
        path.write_text('#!/bin/bash\n' + code, encoding='utf8')
        path.chmod(0o700)
        return str(path)

    def test_all_stages(self):
        for name in ('python3', 'python with spaces'):
            with self.subTest(name=name):
                path = self.executable(name, """echo "$1" >> calls
if [[ "$1" == */parse_entries.py ]]; then touch "${!#}"; fi
""")
                if name == 'python3':
                    self.env['PATH'] = str(self.root) + os.pathsep + self.env['PATH']
                else:
                    self.env['PYTHON'] = path
                    self.executable('python3', 'exit 99')
                log = self.root / 'calls'
                log.write_text('')
                result = self.evaluate()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(log.read_text().splitlines(), ['-c'] + [
                    'src/griffiths/parse_entries.py', 'src/griffiths/validate_entries.py',
                    'src/griffiths/pilot.py'] * 2)

    def test_missing_interpreter(self):
        self.env['PYTHON'] = str(self.root / 'missing')
        result = self.evaluate()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Python executable not found', result.stderr)
        self.assertFalse((self.root / 'data').exists())

    def test_failed_preflight(self):
        self.env['PYTHON'] = self.executable('python3.9', 'exit 1')
        result = self.evaluate()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('python3.9 -m pip install', result.stderr)
        self.assertFalse((self.root / 'data').exists())
