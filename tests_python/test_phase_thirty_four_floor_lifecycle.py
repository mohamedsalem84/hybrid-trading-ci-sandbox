"""Synthetic authority key lifecycle: fixture only, no live service/trading."""
import hashlib
import hmac
import json
import unittest

KEYS={'v1':b'fixture-v1','v2':b'fixture-v2'}

def canon(d):return json.dumps(d,sort_keys=True,separators=(',',':')).encode()
def sign(kid,epoch,nonce,expiry):
    p={'kid':kid,'epoch':epoch,'nonce':nonce,'expiry':expiry,'issuer':'fixture-authority'}
    return {'payload':p,'mac':hmac.new(KEYS[kid],canon(p),hashlib.sha256).hexdigest()}

class Verifier:
    def __init__(self):
        self.active={'v1'};self.revoked=set();self.used=set();self.floor=1
    def rotate(self):self.active.add('v2')
    def revoke(self,kid):self.revoked.add(kid);self.active.discard(kid)
    def verify(self,r,nonce,now,available=True):
        if not available or not isinstance(r,dict):return False
        try:
            p=r['payload'];kid=p['kid'];sig=r['mac']
            if set(p)!={'kid','epoch','nonce','expiry','issuer'}:return False
            if kid not in self.active or kid in self.revoked or kid not in KEYS:return False
            if p['issuer']!='fixture-authority' or p['nonce']!=nonce:return False
            if type(p['epoch']) is not int or type(p['expiry']) is not int:return False
            if p['epoch']<self.floor or now>p['expiry']:return False
            if (kid,nonce) in self.used:return False
            if not isinstance(sig,str) or not hmac.compare_digest(hmac.new(KEYS[kid],canon(p),hashlib.sha256).hexdigest(),sig):return False
            self.used.add((kid,nonce));self.floor=max(self.floor,p['epoch']);return True
        except (KeyError,TypeError,ValueError,AttributeError):return False

class Phase34(unittest.TestCase):
    def setUp(self):self.v=Verifier()
    def test_initial_key(self):self.assertTrue(self.v.verify(sign('v1',2,'n1',20),'n1',10))
    def test_rotate_accept_new(self):
        self.v.rotate();self.assertTrue(self.v.verify(sign('v2',2,'n1',20),'n1',10))
    def test_revoked_old_rejected(self):
        self.v.rotate();self.v.revoke('v1');self.assertFalse(self.v.verify(sign('v1',2,'n1',20),'n1',10))
    def test_replay_rejected(self):
        r=sign('v1',2,'n1',20);self.assertTrue(self.v.verify(r,'n1',10));self.assertFalse(self.v.verify(r,'n1',10))
    def test_expired_rejected(self):self.assertFalse(self.v.verify(sign('v1',2,'n1',9),'n1',10))
    def test_nonce_mismatch(self):self.assertFalse(self.v.verify(sign('v1',2,'n1',20),'n2',10))
    def test_unavailable_authority_fails_closed(self):self.assertFalse(self.v.verify(sign('v1',2,'n1',20),'n1',10,available=False))
    def test_tamper_rejected(self):
        r=sign('v1',2,'n1',20);r['payload']['epoch']=3;self.assertFalse(self.v.verify(r,'n1',10))
    def test_stale_floor_rejected(self):
        self.assertTrue(self.v.verify(sign('v1',4,'n1',20),'n1',10))
        self.assertFalse(self.v.verify(sign('v1',3,'n2',20),'n2',10))
    def test_rejected_attempt_does_not_consume_nonce(self):
        bad=sign('v1',2,'n1',9);self.assertFalse(self.v.verify(bad,'n1',10))
        self.assertTrue(self.v.verify(sign('v1',2,'n1',20),'n1',10))
    def test_revocation_after_success(self):
        self.assertTrue(self.v.verify(sign('v1',2,'n1',20),'n1',10));self.v.revoke('v1')
        self.assertFalse(self.v.verify(sign('v1',3,'n2',20),'n2',10))

if __name__=='__main__':unittest.main()
