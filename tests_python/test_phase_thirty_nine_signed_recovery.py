"""Public synthetic signed recovery; not a real independent authority."""
import hashlib
import hmac
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

KEY=b'public-fixture-only-recovery-secret'
ISSUER='fixture-recovery-issuer'

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':')).encode('utf-8')

def signed(epoch=5,nonce='request-1',revoked=('old-key',),issuer=ISSUER,key=KEY):
    p={'issuer':issuer,'epoch':epoch,'nonce':nonce,'revoked':sorted(revoked),'purpose':'restore-only'}
    return {'payload':p,'mac':hmac.new(key,canonical(p),hashlib.sha256).hexdigest()}

class Recovery:
    def __init__(self,root):
        self.root=Path(root);self.registry=self.root/'registry.db';self.restored=self.root/'restored.db'
        self.approvals_enabled=False
    def bootstrap_fixture(self):
        # Explicit test setup only. Never called by restore or on restart.
        with sqlite3.connect(self.registry) as c:
            c.execute('CREATE TABLE floor(epoch INTEGER NOT NULL)')
            c.execute('CREATE TABLE used(nonce TEXT PRIMARY KEY)')
            c.execute('CREATE TABLE revoked(kid TEXT PRIMARY KEY)')
            c.execute('INSERT INTO floor VALUES(5)')
            c.execute('INSERT INTO revoked VALUES(?)',('old-key',))
    def restore(self,receipt,interrupt=False):
        if self.restored.exists() or not self.registry.is_file() or not isinstance(receipt,dict):return False
        staged=self.root/'staged.db'
        if staged.exists():return False
        try:
            p=receipt['payload'];mac=receipt['mac']
            if set(p)!={'issuer','epoch','nonce','revoked','purpose'}:return False
            if p['issuer']!=ISSUER or p['purpose']!='restore-only':return False
            if type(p['epoch']) is not int or p['epoch']<1:return False
            if not isinstance(p['nonce'],str) or not p['nonce']:return False
            if not isinstance(p['revoked'],list) or not all(isinstance(k,str) for k in p['revoked']):return False
            if not isinstance(mac,str) or not hmac.compare_digest(mac,hmac.new(KEY,canonical(p),hashlib.sha256).hexdigest()):return False
            with sqlite3.connect('file:'+str(self.registry)+'?mode=rw',uri=True) as c:
                c.execute('BEGIN IMMEDIATE')
                floor=c.execute('SELECT epoch FROM floor').fetchone()[0]
                revoked={row[0] for row in c.execute('SELECT kid FROM revoked')}
                if p['epoch']<floor or not revoked.issubset(set(p['revoked'])):return False
                if c.execute('SELECT 1 FROM used WHERE nonce=?',(p['nonce'],)).fetchone():return False
                with sqlite3.connect(staged) as out:
                    out.execute('CREATE TABLE state(epoch INTEGER NOT NULL)')
                    out.execute('CREATE TABLE revoked(kid TEXT PRIMARY KEY)')
                    out.execute('INSERT INTO state VALUES(?)',(p['epoch'],))
                    out.executemany('INSERT INTO revoked VALUES(?)',[(k,) for k in sorted(set(p['revoked']))])
                if interrupt:raise RuntimeError('synthetic crash before registry commit')
                c.execute('INSERT INTO used VALUES(?)',(p['nonce'],))
                c.execute('UPDATE floor SET epoch=?',(p['epoch'],))
            # Registry committed first. A crash here fails closed and requires operator review.
            os.replace(staged,self.restored)
            return True
        except (KeyError,TypeError,ValueError,sqlite3.Error,OSError,RuntimeError):return False
        finally:
            if staged.exists():staged.unlink()
    def state(self):
        if not self.restored.is_file():return None
        with sqlite3.connect(self.restored) as c:
            return c.execute('SELECT epoch FROM state').fetchone()[0],{r[0] for r in c.execute('SELECT kid FROM revoked')}

class Phase39(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=self.tmp.name
        self.r=Recovery(self.root);self.r.bootstrap_fixture()
    def tearDown(self):self.tmp.cleanup()
    def test_valid_signed_restore(self):self.assertTrue(self.r.restore(signed()));self.assertEqual(self.r.state()[0],5)
    def test_wrong_signature(self):self.assertFalse(self.r.restore(signed(key=b'wrong')))
    def test_tampered_epoch(self):
        p=signed();p['payload']['epoch']=6;self.assertFalse(self.r.restore(p))
    def test_wrong_issuer(self):self.assertFalse(self.r.restore(signed(issuer='other')))
    def test_missing_proof(self):self.assertFalse(self.r.restore(None))
    def test_stale_floor(self):self.assertFalse(self.r.restore(signed(epoch=4)))
    def test_revoked_key_retained(self):self.assertFalse(self.r.restore(signed(revoked=())))
    def test_revocations_in_restored_db(self):
        self.assertTrue(self.r.restore(signed()));self.assertIn('old-key',self.r.state()[1])
    def test_interrupted_staging_fails_closed(self):
        self.assertFalse(self.r.restore(signed(),interrupt=True));self.assertIsNone(self.r.state())
    def test_retry_after_precommit_interruption(self):
        self.assertFalse(self.r.restore(signed(),interrupt=True));self.assertTrue(self.r.restore(signed()))
    def test_replay_registry_survives_restart(self):
        self.assertTrue(self.r.restore(signed()));self.r=Recovery(self.root)
        self.r.restored.unlink();self.assertFalse(self.r.restore(signed()))
    def test_floor_survives_restart(self):
        self.assertTrue(self.r.restore(signed(epoch=7)));self.r=Recovery(self.root)
        self.r.restored.unlink();self.assertFalse(self.r.restore(signed(epoch=6,nonce='request-2')))
    def test_missing_registry_fails_closed(self):
        self.r.registry.unlink();self.assertFalse(self.r.restore(signed()));self.assertFalse(self.r.registry.exists())
    def test_no_overwrite(self):
        self.assertTrue(self.r.restore(signed()));before=self.r.restored.read_bytes()
        self.assertFalse(self.r.restore(signed(epoch=6,nonce='request-2')));self.assertEqual(before,self.r.restored.read_bytes())
    def test_approvals_disabled(self):
        self.assertTrue(self.r.restore(signed()));self.assertFalse(self.r.approvals_enabled)

if __name__=='__main__':unittest.main()
