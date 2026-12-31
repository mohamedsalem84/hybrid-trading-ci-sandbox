"""Synthetic recovery proof contract. No trusted approvals or live authority."""
import hashlib
import hmac
import json
import unittest

KEY=b'public-fixture-recovery-key'
def canon(p):return json.dumps(p,sort_keys=True,separators=(',',':')).encode()
def proof(epoch,nonce,issuer='fixture-recovery-authority',revoked=(),key=KEY):
    p={'issuer':issuer,'epoch':epoch,'nonce':nonce,'revoked':sorted(revoked),'purpose':'restore-only'}
    return {'payload':p,'mac':hmac.new(key,canon(p),hashlib.sha256).hexdigest()}

class Recovery:
    def __init__(self):self.used=set();self.floor=5;self.revoked={'old-key'};self.approvals_enabled=False
    def inspect(self,r,nonce,available=True):
        if not available or not isinstance(r,dict):return False
        try:
            p=r['payload'];mac=r['mac']
            if set(p)!={'issuer','epoch','nonce','revoked','purpose'}:return False
            if p['issuer']!='fixture-recovery-authority' or p['purpose']!='restore-only':return False
            if p['nonce']!=nonce or nonce in self.used:return False
            if type(p['epoch']) is not int or p['epoch']<self.floor:return False
            if not isinstance(p['revoked'],list) or not all(isinstance(x,str) for x in p['revoked']):return False
            if not self.revoked.issubset(set(p['revoked'])):return False
            if not isinstance(mac,str) or not hmac.compare_digest(mac,hmac.new(KEY,canon(p),hashlib.sha256).hexdigest()):return False
            self.used.add(nonce);self.floor=p['epoch'];self.revoked.update(p['revoked']);return True
        except (KeyError,TypeError,ValueError,AttributeError):return False

class Phase37(unittest.TestCase):
    def setUp(self):self.r=Recovery()
    def test_valid_recovery_evidence(self):self.assertTrue(self.r.inspect(proof(5,'n1',revoked={'old-key'}),'n1'))
    def test_missing_evidence(self):self.assertFalse(self.r.inspect(None,'n1'))
    def test_wrong_issuer(self):self.assertFalse(self.r.inspect(proof(5,'n1',issuer='other',revoked={'old-key'}),'n1'))
    def test_wrong_nonce(self):self.assertFalse(self.r.inspect(proof(5,'n1',revoked={'old-key'}),'n2'))
    def test_stale_epoch(self):self.assertFalse(self.r.inspect(proof(4,'n1',revoked={'old-key'}),'n1'))
    def test_revoked_key_not_resurrected(self):self.assertFalse(self.r.inspect(proof(5,'n1',revoked=[]),'n1'))
    def test_replay_denied(self):
        p=proof(5,'n1',revoked={'old-key'});self.assertTrue(self.r.inspect(p,'n1'));self.assertFalse(self.r.inspect(p,'n1'))
    def test_tamper_denied(self):
        p=proof(5,'n1',revoked={'old-key'});p['payload']['epoch']=9;self.assertFalse(self.r.inspect(p,'n1'))
    def test_unavailable_denied(self):self.assertFalse(self.r.inspect(proof(5,'n1',revoked={'old-key'}),'n1',available=False))
    def test_invalid_signature_denied(self):self.assertFalse(self.r.inspect(proof(5,'n1',revoked={'old-key'},key=b'wrong'),'n1'))
    def test_approvals_remain_disabled(self):
        self.assertTrue(self.r.inspect(proof(5,'n1',revoked={'old-key'}),'n1'));self.assertFalse(self.r.approvals_enabled)
    def test_failed_attempt_does_not_consume(self):
        self.assertFalse(self.r.inspect(proof(4,'n1',revoked={'old-key'}),'n1'))
        self.assertTrue(self.r.inspect(proof(5,'n1',revoked={'old-key'}),'n1'))

if __name__=='__main__':unittest.main()
