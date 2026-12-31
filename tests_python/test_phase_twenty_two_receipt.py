import unittest
from datetime import datetime, timezone, timedelta
from public_contract.phase_twenty_two_receipt import fixture_sign, verify_receipt

class Phase22Tests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,1,1,tzinfo=timezone.utc)
        self.key=b'public-synthetic-fixture-not-a-provider-key'
        self.receipt={'schema_version':1,'receipt_id':'fixture-001','provider_id':'fixture-provider','key_id':'v1','instrument':'BTC/USD','observed_at':self.now.isoformat(),'price':100,'content_digest':'a'*64}
        self.trust={'fixture-provider':{'v1':{'state':'active','key':self.key}}}

    def check(self, receipt=None, signature=None, trust=None):
        r=self.receipt if receipt is None else receipt
        s=fixture_sign(self.key,self.receipt) if signature is None else signature
        return verify_receipt(r,s,self.trust if trust is None else trust,self.now)

    def test_valid_fixture(self): self.assertTrue(self.check())
    def test_tamper_price(self): self.assertFalse(self.check(receipt={**self.receipt,'price':101}))
    def test_unknown_provider(self): self.assertFalse(self.check(trust={}))
    def test_revoked_key(self): self.assertFalse(self.check(trust={'fixture-provider':{'v1':{'state':'revoked','key':self.key}}}))
    def test_unknown_key(self): self.assertFalse(self.check(receipt={**self.receipt,'key_id':'v2'}))
    def test_future_receipt(self): self.assertFalse(self.check(receipt={**self.receipt,'observed_at':(self.now+timedelta(seconds=1)).isoformat()}))
    def test_stale_receipt(self): self.assertFalse(self.check(receipt={**self.receipt,'observed_at':(self.now-timedelta(seconds=121)).isoformat()}))
    def test_missing_field(self):
        r=dict(self.receipt);r.pop('receipt_id');self.assertFalse(self.check(receipt=r))
    def test_extra_field(self): self.assertFalse(self.check(receipt={**self.receipt,'trusted':True}))
    def test_wrong_signature(self): self.assertFalse(self.check(signature='0'*64))
    def test_bad_price(self): self.assertFalse(self.check(receipt={**self.receipt,'price':-1}))
    def test_wrong_schema(self): self.assertFalse(self.check(receipt={**self.receipt,'schema_version':2}))

if __name__=='__main__': unittest.main()
