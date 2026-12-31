"""Synthetic restore-only SQLite fixture, no live authority or approvals."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

class RecoveryFixture:
    def __init__(self,root,expected_floor=5):
        self.root=Path(root);self.db=self.root/'restored.db';self.floor=expected_floor
        self.used=set();self.revoked={'old-key'};self.approvals_enabled=False
    def restore(self,proof,crash=False):
        if self.db.exists() or not isinstance(proof,dict):return False
        if set(proof)!={'issuer','epoch','nonce','revoked','authenticated'}:return False
        if proof['issuer']!='fixture-authority' or proof['authenticated'] is not True:return False
        if type(proof['epoch']) is not int or proof['epoch']<self.floor:return False
        if not isinstance(proof['nonce'],str) or not proof['nonce'] or proof['nonce'] in self.used:return False
        if not isinstance(proof['revoked'],list) or not all(isinstance(x,str) for x in proof['revoked']):return False
        if not self.revoked.issubset(set(proof['revoked'])):return False
        staged=self.root/'staged.db'
        try:
            if staged.exists():return False
            with sqlite3.connect(staged) as c:
                c.execute('CREATE TABLE state(epoch INTEGER NOT NULL)')
                c.execute('CREATE TABLE revoked(kid TEXT PRIMARY KEY)')
                c.execute('INSERT INTO state VALUES(?)',(proof['epoch'],))
                c.executemany('INSERT INTO revoked VALUES(?)',[(k,) for k in sorted(set(proof['revoked']))])
            if crash:raise RuntimeError('fixture interruption before publish')
            os.replace(staged,self.db)
            self.used.add(proof['nonce']);self.floor=proof['epoch'];return True
        except (OSError,sqlite3.Error,RuntimeError):
            if staged.exists():staged.unlink()
            return False
    def state(self):
        if not self.db.exists():return None
        with sqlite3.connect(self.db) as c:
            return (c.execute('SELECT epoch FROM state').fetchone()[0],{r[0] for r in c.execute('SELECT kid FROM revoked')})

def evidence(epoch=5,nonce='n1',revoked=None):
    return {'issuer':'fixture-authority','epoch':epoch,'nonce':nonce,'revoked':['old-key'] if revoked is None else revoked,'authenticated':True}

class Phase38(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.f=RecoveryFixture(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def test_valid_restore(self):self.assertTrue(self.f.restore(evidence()));self.assertEqual(self.f.state()[0],5)
    def test_missing_proof(self):self.assertFalse(self.f.restore(None))
    def test_stale_epoch(self):self.assertFalse(self.f.restore(evidence(epoch=4)))
    def test_missing_revocation(self):self.assertFalse(self.f.restore(evidence(revoked=[])))
    def test_wrong_issuer(self):
        p=evidence();p['issuer']='other';self.assertFalse(self.f.restore(p))
    def test_unverified_proof(self):
        p=evidence();p['authenticated']=False;self.assertFalse(self.f.restore(p))
    def test_interrupted_staging_no_published_db(self):
        self.assertFalse(self.f.restore(evidence(),crash=True));self.assertIsNone(self.f.state())
    def test_retry_after_interruption(self):
        self.assertFalse(self.f.restore(evidence(),crash=True));self.assertTrue(self.f.restore(evidence()))
    def test_replay_cannot_replace_database(self):
        self.assertTrue(self.f.restore(evidence()));self.assertFalse(self.f.restore(evidence()))
    def test_revoked_keys_retained(self):
        self.assertTrue(self.f.restore(evidence()));self.assertIn('old-key',self.f.state()[1])
    def test_approvals_disabled(self):
        self.assertTrue(self.f.restore(evidence()));self.assertFalse(self.f.approvals_enabled)
    def test_no_auto_repair_existing_db(self):
        self.assertTrue(self.f.restore(evidence()));before=self.f.db.read_bytes()
        self.assertFalse(self.f.restore(evidence(nonce='n2',epoch=6)));self.assertEqual(before,self.f.db.read_bytes())

if __name__=='__main__':unittest.main()
