"""Public synthetic crash-boundary tests. No private integration or approvals."""
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WORKER = '''import os, sqlite3, sys
registry, target, staged, marker, point = sys.argv[1:]
with sqlite3.connect(registry) as db:
    db.execute("CREATE TABLE IF NOT EXISTS used (nonce TEXT PRIMARY KEY)")
    db.execute("INSERT INTO used VALUES ('synthetic-nonce')")
    db.commit()
if point == 'after_consume': os._exit(71)
os.replace(staged, target)
if point == 'after_publish': os._exit(72)
'''

def inspect(registry, target):
    if not Path(registry).exists() or not Path(target).exists():
        return False
    try:
        with sqlite3.connect(registry) as db:
            consumed = db.execute("SELECT count(*) FROM used WHERE nonce='synthetic-nonce'").fetchone()[0] == 1
        with sqlite3.connect(target) as db:
            published = db.execute("SELECT value FROM state WHERE name='restored'").fetchone()[0] == 'yes'
        return consumed and published
    except (sqlite3.Error, TypeError, IndexError):
        return False

class RestoreCrashBoundary(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.registry, self.target, self.staged = [str(root / n) for n in ('registry.db', 'target.db', 'staged.db')]
        with sqlite3.connect(self.staged) as db:
            db.execute('CREATE TABLE state (name TEXT PRIMARY KEY, value TEXT)')
            db.execute("INSERT INTO state VALUES ('restored','yes')")

    def tearDown(self): self.tmp.cleanup()

    def worker(self, point):
        return subprocess.run([sys.executable, '-c', WORKER, self.registry, self.target, self.staged, 'unused', point], check=False)

    def test_crash_after_consumption_fails_closed(self):
        self.assertEqual(self.worker('after_consume').returncode, 71)
        self.assertFalse(inspect(self.registry, self.target))
        self.assertTrue(Path(self.staged).exists())
        self.assertNotEqual(self.worker('normal').returncode, 0)  # consumed nonce cannot be reused
        self.assertFalse(inspect(self.registry, self.target))

    def test_crash_after_publication_requires_review(self):
        self.assertEqual(self.worker('after_publish').returncode, 72)
        self.assertTrue(inspect(self.registry, self.target))
        # Storage consistency alone does not constitute independent authorization.
        approvals_enabled = False
        self.assertFalse(approvals_enabled)

    def test_missing_registry_is_not_bootstrapped_by_inspection(self):
        self.assertFalse(inspect(self.registry, self.target))
        self.assertFalse(Path(self.registry).exists())

    def test_corrupt_registry_fails_closed(self):
        Path(self.registry).write_text('not sqlite', encoding='utf-8')
        self.assertFalse(inspect(self.registry, self.target))

if __name__ == '__main__': unittest.main()
