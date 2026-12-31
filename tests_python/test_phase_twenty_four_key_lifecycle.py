import unittest
from datetime import datetime,timezone
from public_contract.phase_twenty_two_receipt import fixture_sign
from public_contract.phase_twenty_four_key_lifecycle import FixtureTrustRegistry,lifecycle_gate

class Phase24Tests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,1,1,tzinfo=timezone.utc)
        self.k1=b'fixture-provider-key-v1';self.k2=b'fixture-provider-key-v2'
        self.registry=FixtureTrustRegistry()
        self.registry.add('provider','fixture-provider','v1',self.k1)
        self.registry.add('verifier','fixture-verifier','v1',b'fixture-verifier-key')
        self.receipt={'schema_version':1,'receipt_id':'r24','provider_id':'fixture-provider','key_id':'v1','instrument':'ETH/USD','observed_at':self.now.isoformat(),'price':200,'content_digest':'a'*64}

    def check(self,receipt=None,signature=None,**kwargs):
        r=self.receipt if receipt is None else receipt
        sig=fixture_sign(self.k1,self.receipt) if signature is None else signature
        args=dict(registry=self.registry,receipt=r,signature=sig,now=self.now,verifier_id='fixture-verifier',verifier_key_id='v1',verifier_attested=True,halted=False)
        args.update(kwargs)
        return lifecycle_gate(**args)

    def test_initial_fixture(self):self.assertTrue(self.check())
    def test_provider_revocation(self):
        self.registry.revoke('provider','fixture-provider','v1');self.assertFalse(self.check())
    def test_verifier_revocation(self):
        self.registry.revoke('verifier','fixture-verifier','v1');self.assertFalse(self.check())
    def test_rotation_rejects_old(self):
        self.registry.add('provider','fixture-provider','v2',self.k2)
        self.registry.revoke('provider','fixture-provider','v1')
        self.assertFalse(self.check())
        r={**self.receipt,'key_id':'v2'}
        self.assertTrue(self.check(receipt=r,signature=fixture_sign(self.k2,r)))
    def test_unknown_provider_key(self):self.assertFalse(self.check(receipt={**self.receipt,'key_id':'unknown'}))
    def test_unknown_verifier_key(self):self.assertFalse(self.check(verifier_key_id='unknown'))
    def test_unattested_verifier(self):self.assertFalse(self.check(verifier_attested=False))
    def test_halt(self):self.assertFalse(self.check(halted=True))
    def test_wrong_signature(self):self.assertFalse(self.check(signature='0'*64))
    def test_no_key_overwrite(self):
        with self.assertRaises(ValueError):self.registry.add('provider','fixture-provider','v1',b'other')
    def test_revoked_cannot_reactivate_by_add(self):
        self.registry.revoke('provider','fixture-provider','v1')
        with self.assertRaises(ValueError):self.registry.add('provider','fixture-provider','v1',self.k1)
    def test_role_separation(self):self.assertFalse(self.check(verifier_id='fixture-provider'))

if __name__=='__main__':unittest.main()
