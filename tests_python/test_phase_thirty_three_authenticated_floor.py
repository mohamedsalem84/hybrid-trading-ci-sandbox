"""Synthetic authenticated external-floor response contract. No live service or trading."""
import hashlib
import hmac
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

KEY = b'fixture-only-not-production'
ISSUER = 'synthetic-floor-authority'

def canonical(payload):
    return json.dumps(payload,sort_keys=True,separators=(',',':')).encode()

def response(epoch, nonce='request-1', issuer=ISSUER, key=KEY):
    payload={'issuer':issuer,'epoch':epoch,'nonce':nonce}
    return {'payload':payload,'mac':hmac.new(key,canonical(payload),hashlib.sha256).hexdigest()}

def verify(receipt, expected_nonce, trusted_key=KEY):
    try:
        payload=receipt['payload']
        if set(payload)!={'issuer','epoch','nonce'} or payload['issuer']!=ISSUER or payload['nonce']!=expected_nonce:return None
        if type(payload['epoch']) is not int or payload['epoch']<1:return None
        sig=receipt['mac']
        if not isinstance(sig,str) or len(sig)!=64:return None
        if not hmac.compare_digest(hmac.new(trusted_key,canonical(payload),hashlib.sha256).hexdigest(),sig):return None
        return payload['epoch']
    except (KeyError,TypeError,ValueError,AttributeError):return None

def inspect(root, receipt, nonce='request-1'):
    floor=verify(receipt,nonce) if receipt is not None else None
    if floor is None:return False
    try:
        with sqlite3.connect(root/'trust.db') as c:
            if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':return False
            epoch=c.execute('SELECT epoch FROM trust').fetchone()[0]
        w=int((root/'witness.txt').read_text());a=int((root/'authority.txt').read_text())
        return type(epoch) is int and epoch>=floor and epoch==w==a
    except (OSError,ValueError,TypeError,sqlite3.Error,IndexError):return False

class Phase33(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        with sqlite3.connect(self.root/'trust.db') as c:
            c.execute('CREATE TABLE trust(epoch INTEGER)');c.execute('INSERT INTO trust VALUES(4)')
        (self.root/'witness.txt').write_text('4');(self.root/'authority.txt').write_text('4')
    def tearDown(self):self.tmp.cleanup()
    def test_valid_receipt(self):self.assertTrue(inspect(self.root,response(4)))
    def test_all_three_rolled_back(self):
        with sqlite3.connect(self.root/'trust.db') as c:c.execute('UPDATE trust SET epoch=3')
        (self.root/'witness.txt').write_text('3');(self.root/'authority.txt').write_text('3')
        self.assertFalse(inspect(self.root,response(4)))
    def test_missing_response(self):self.assertFalse(inspect(self.root,None))
    def test_bad_signature(self):
        r=response(4);r['mac']='0'*64;self.assertFalse(inspect(self.root,r))
    def test_wrong_issuer(self):self.assertFalse(inspect(self.root,response(4,issuer='attacker')))
    def test_wrong_nonce(self):self.assertFalse(inspect(self.root,response(4,nonce='old-request')))
    def test_untrusted_signing_key(self):self.assertFalse(inspect(self.root,response(4,key=b'other')))
    def test_invalid_epoch(self):self.assertFalse(inspect(self.root,response(0)))
    def test_partial_store_mismatch(self):
        (self.root/'witness.txt').write_text('3');self.assertFalse(inspect(self.root,response(4)))
    def test_missing_authority(self):
        (self.root/'authority.txt').unlink();self.assertFalse(inspect(self.root,response(4)))
    def test_no_auto_repair(self):
        (self.root/'witness.txt').write_text('3');before=(self.root/'witness.txt').read_bytes()
        self.assertFalse(inspect(self.root,response(4)));self.assertEqual(before,(self.root/'witness.txt').read_bytes())

if __name__=='__main__':unittest.main()
