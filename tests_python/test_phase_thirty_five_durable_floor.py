"""Synthetic SQLite-persisted floor state, not an independent authority."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

class DurableFloor:
    def __init__(self,path):
        self.path=path
        with sqlite3.connect(path) as c:
            c.execute('CREATE TABLE IF NOT EXISTS state(epoch INTEGER NOT NULL)')
            c.execute('CREATE TABLE IF NOT EXISTS revoked(kid TEXT PRIMARY KEY)')
            c.execute('CREATE TABLE IF NOT EXISTS used(nonce TEXT PRIMARY KEY)')
            if not c.execute('SELECT 1 FROM state').fetchone():c.execute('INSERT INTO state VALUES(1)')
    def epoch(self):
        with sqlite3.connect(self.path) as c:return c.execute('SELECT epoch FROM state').fetchone()[0]
    def revoke(self,kid):
        with sqlite3.connect(self.path) as c:c.execute('INSERT OR IGNORE INTO revoked VALUES(?)',(kid,))
    def accept(self,kid,nonce,epoch,available=True,crash=False):
        if not available or not kid or not nonce or type(epoch) is not int:return False
        try:
            with sqlite3.connect(self.path,timeout=3) as c:
                c.execute('BEGIN IMMEDIATE')
                if c.execute('SELECT 1 FROM revoked WHERE kid=?',(kid,)).fetchone():return False
                if c.execute('SELECT 1 FROM used WHERE nonce=?',(nonce,)).fetchone():return False
                floor=c.execute('SELECT epoch FROM state').fetchone()[0]
                if epoch<floor:return False
                c.execute('INSERT INTO used VALUES(?)',(nonce,))
                c.execute('UPDATE state SET epoch=?',(epoch,))
                if crash:raise RuntimeError('synthetic interruption before commit')
            return True
        except (sqlite3.Error,RuntimeError):return False

class Phase35(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=str(Path(self.tmp.name)/'floor.db');self.f=DurableFloor(self.path)
    def tearDown(self):self.tmp.cleanup()
    def restart(self):self.f=DurableFloor(self.path)
    def test_initial_epoch(self):self.assertEqual(self.f.epoch(),1)
    def test_epoch_persists(self):
        self.assertTrue(self.f.accept('v1','n1',3));self.restart();self.assertEqual(self.f.epoch(),3)
    def test_replay_persists(self):
        self.assertTrue(self.f.accept('v1','n1',2));self.restart();self.assertFalse(self.f.accept('v1','n1',2))
    def test_revocation_persists(self):
        self.f.revoke('v1');self.restart();self.assertFalse(self.f.accept('v1','n1',2))
    def test_stale_epoch_after_restart(self):
        self.assertTrue(self.f.accept('v1','n1',4));self.restart();self.assertFalse(self.f.accept('v1','n2',3))
    def test_unavailable_fails_closed(self):self.assertFalse(self.f.accept('v1','n1',2,available=False))
    def test_interrupted_transaction_not_consumed(self):
        self.assertFalse(self.f.accept('v1','n1',2,crash=True));self.restart()
        self.assertEqual(self.f.epoch(),1);self.assertTrue(self.f.accept('v1','n1',2))
    def test_rejected_attempt_not_consumed(self):
        self.assertFalse(self.f.accept('v1','n1',0));self.assertTrue(self.f.accept('v1','n1',2))
    def test_revocation_blocks_after_restart(self):
        self.assertTrue(self.f.accept('v1','n1',2));self.f.revoke('v1');self.restart();self.assertFalse(self.f.accept('v1','n2',3))
    def test_missing_db_not_trusted_as_existing_state(self):
        self.assertTrue(self.f.accept('v1','n1',4));os.remove(self.path)
        # A new local DB can reset to epoch 1: demonstrates missing independent rollback protection.
        self.restart();self.assertEqual(self.f.epoch(),1)
    def test_no_trading_approval_surface(self):self.assertFalse(hasattr(self.f,'issue_trusted_approval'))

if __name__=='__main__':unittest.main()
