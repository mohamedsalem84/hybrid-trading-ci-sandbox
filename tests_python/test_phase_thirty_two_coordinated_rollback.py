"""Synthetic coordinated rollback tests; independent floor is a test fixture only."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path


def write_epoch(db, epoch):
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS trust(epoch INTEGER NOT NULL)')
        c.execute('DELETE FROM trust')
        c.execute('INSERT INTO trust VALUES (?)', (epoch,))


def inspect(root, independent_floor=None):
    """Fail closed when an independently supplied monotonic floor is unavailable."""
    try:
        if not isinstance(independent_floor, int) or independent_floor < 1:
            return False
        with sqlite3.connect(root/'trust.db') as c:
            if c.execute('PRAGMA integrity_check').fetchone()[0] != 'ok': return False
            epoch = c.execute('SELECT epoch FROM trust').fetchone()[0]
        witness = int((root/'witness.txt').read_text())
        authority = int((root/'authority.txt').read_text())
        return isinstance(epoch, int) and epoch >= independent_floor and epoch == witness == authority
    except (OSError, ValueError, TypeError, sqlite3.Error, IndexError):
        return False


class CoordinatedRollback(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        self.db = self.root/'trust.db'; self.w = self.root/'witness.txt'; self.a = self.root/'authority.txt'
        self.set_epoch(3)
    def tearDown(self): self.tmp.cleanup()
    def set_epoch(self, n):
        write_epoch(self.db, n); self.w.write_text(str(n)); self.a.write_text(str(n))
    def test_current_epoch_with_floor_accepted(self): self.assertTrue(inspect(self.root, 3))
    def test_all_three_rolled_back_denied_with_external_floor(self):
        self.set_epoch(2); self.assertFalse(inspect(self.root, 3))
    def test_all_three_rolled_back_would_look_consistent_without_floor(self):
        self.set_epoch(2)
        self.assertEqual((2,2,2), (sqlite3.connect(self.db).execute('SELECT epoch FROM trust').fetchone()[0],int(self.w.read_text()),int(self.a.read_text())))
        self.assertFalse(inspect(self.root, None))
    def test_missing_floor_denied(self): self.assertFalse(inspect(self.root))
    def test_invalid_floor_denied(self): self.assertFalse(inspect(self.root, 0))
    def test_partial_rollback_denied(self):
        self.w.write_text('2'); self.assertFalse(inspect(self.root, 3))
    def test_future_floor_denied(self): self.assertFalse(inspect(self.root, 4))
    def test_corrupt_authority_denied(self):
        self.a.write_text('invalid'); self.assertFalse(inspect(self.root, 3))
    def test_no_auto_repair(self):
        self.set_epoch(2); before=(self.w.read_bytes(),self.a.read_bytes())
        self.assertFalse(inspect(self.root, 3)); self.assertEqual(before,(self.w.read_bytes(),self.a.read_bytes()))

if __name__ == '__main__': unittest.main()
