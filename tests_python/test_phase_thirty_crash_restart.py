"""Synthetic process crash tests. No trading or external provider integration."""
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHILD = r'''
import os, sqlite3, sys
p, mode = sys.argv[1:]
c = sqlite3.connect(p, timeout=3)
c.execute('PRAGMA journal_mode=DELETE')
c.execute('CREATE TABLE IF NOT EXISTS trust (epoch INTEGER NOT NULL)')
if not c.execute('SELECT 1 FROM trust').fetchone():
 c.execute('INSERT INTO trust VALUES (1)');c.commit()
if mode == 'before_commit':
 c.execute('BEGIN IMMEDIATE')
 c.execute('UPDATE trust SET epoch=2')
 os._exit(71)
if mode == 'after_commit':
 c.execute('BEGIN IMMEDIATE')
 c.execute('UPDATE trust SET epoch=2')
 c.commit()
 os._exit(72)
raise SystemExit(3)
'''


def inspect(db, witness, authority):
    """Fail closed unless all three local synthetic epochs are readable and equal."""
    try:
        with sqlite3.connect(db) as conn:
            epoch = conn.execute('SELECT epoch FROM trust').fetchone()[0]
            integrity = conn.execute('PRAGMA integrity_check').fetchone()[0]
        w = int(Path(witness).read_text(encoding='ascii').strip())
        a = int(Path(authority).read_text(encoding='ascii').strip())
        return integrity == 'ok' and epoch > 0 and epoch == w == a
    except (OSError, ValueError, TypeError, sqlite3.Error, IndexError):
        return False


class CrashRestartTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.db, self.witness, self.authority = (root / n for n in ('trust.db', 'witness.txt', 'authority.txt'))
        self.witness.write_text('1', encoding='ascii')
        self.authority.write_text('1', encoding='ascii')
        with sqlite3.connect(self.db) as conn:
            conn.execute('CREATE TABLE trust(epoch INTEGER NOT NULL)')
            conn.execute('INSERT INTO trust VALUES (1)')

    def tearDown(self):
        self.tmp.cleanup()

    def crash(self, mode):
        p = subprocess.run([sys.executable, '-c', CHILD, str(self.db), mode], cwd=ROOT, capture_output=True, text=True, timeout=10, check=False)
        self.assertEqual(p.returncode, 71 if mode == 'before_commit' else 72, p.stderr)

    def test_uncommitted_crash_rolls_back_and_restart_checks_consistency(self):
        self.crash('before_commit')
        self.assertTrue(inspect(self.db, self.witness, self.authority))
        with sqlite3.connect(self.db) as conn:
            self.assertEqual(conn.execute('SELECT epoch FROM trust').fetchone()[0], 1)

    def test_committed_crash_without_witness_update_denied(self):
        self.crash('after_commit')
        self.assertFalse(inspect(self.db, self.witness, self.authority))

    def test_committed_crash_with_one_witness_advanced_denied(self):
        self.crash('after_commit')
        self.witness.write_text('2', encoding='ascii')
        self.assertFalse(inspect(self.db, self.witness, self.authority))

    def test_missing_authority_after_crash_denied(self):
        self.crash('after_commit')
        self.authority.unlink()
        self.assertFalse(inspect(self.db, self.witness, self.authority))

    def test_corrupt_witness_after_crash_denied(self):
        self.crash('after_commit')
        self.witness.write_text('invalid', encoding='ascii')
        self.assertFalse(inspect(self.db, self.witness, self.authority))

    def test_no_automatic_repair_on_restart(self):
        self.crash('after_commit')
        before = (self.witness.read_bytes(), self.authority.read_bytes())
        self.assertFalse(inspect(self.db, self.witness, self.authority))
        self.assertEqual(before, (self.witness.read_bytes(), self.authority.read_bytes()))


if __name__ == '__main__':
    unittest.main()
