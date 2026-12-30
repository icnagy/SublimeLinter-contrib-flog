import re
import runpy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


class FlogOutputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Load the plugin outside Sublime Text without starting a linter.
        plugin = Path(__file__).resolve().parents[1] / 'linter.py'
        lint = SimpleNamespace(RubyLinter=object, LintMatch=object)
        with patch.dict(sys.modules, {'SublimeLinter.lint': lint}):
            cls.pattern = re.compile(runpy.run_path(str(plugin))['Flog'].regex)

    def test_preserve_filename_and_range(self):
        for path in (
            'C:/Users/me/AppData/Local/Temp/tmpabc.rb',
            r'D:\Ruby Projects\lib\test.rb',
            '/home/me/with spaces/test.rb',
            'lib/sample.rb',
        ):
            with self.subTest(path=path):
                line = '    55.5: main#tangled                     {}:5-20'.format(path)
                match = self.pattern.match(line)
                self.assertIsNotNone(match)
                self.assertEqual(match.groupdict(), {
                    'message': '55.5',
                    'filename': path,
                    'line': '5',
                    'end_line': '20',
                })

    def test_method_with_slash(self):
        match = self.pattern.match('  13.0: Number#/ /tmp/numbers.rb:8-12')
        self.assertIsNotNone(match)
        self.assertEqual(match.group('filename'), '/tmp/numbers.rb')

    def test_ignore_summary_lines(self):
        for line in ('  57.0: flog total', '  28.5: flog/method average'):
            with self.subTest(line=line):
                self.assertIsNone(self.pattern.match(line))
