# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Exercise the log merger with temporary framework and node logs."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import combine_logs


class CombineLogsTest(unittest.TestCase):
    def test_empty_node_log(self):
        with TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / 'test_framework.log').write_text(
                '2024-04-03T10:00:01Z test failed\n', encoding='utf-8')
            for node in ('node0', 'node1'):
                (root / node / 'regtest').mkdir(parents=True)
            (root / 'node0' / 'regtest' / 'debug.log').touch()
            (root / 'node1' / 'regtest' / 'debug.log').write_text(
                '2024-04-03T10:00:00Z started\n', encoding='utf-8')

            events = list(combine_logs.read_logs(tmpdir))
            self.assertEqual([event.source for event in events], ['node1', 'test'])

    def test_blank_lines_before_first_event(self):
        with TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / 'test_framework.log'
            first = '2024-04-03T10:00:00.000000Z started'
            for text, expected in (('\n', []), (' \t\n', []), (' \t\n' + first, [first])):
                with self.subTest(text=text):
                    path.write_text(text, encoding='utf-8')
                    events = list(combine_logs.get_log_events('test', path))
                    self.assertEqual([event.event for event in events], expected)
