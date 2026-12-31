import concurrent.futures
import hashlib
import os
import tempfile
import unittest
from datetime import datetime,timezone,timedelta
from public_contract.phase_twenty_two_receipt import canonical,fixture_sign
from public_contract.phase_eighteen_registry import DurableReplayRegistry
from public_contract.phase_twenty_three_pipeline import fixture_pipeline

class Phase23Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=os.path.join(self.tmp.name,'registry.db')
        self.registry=DurableReplayRegistry(self.db)
        self.now=datetime(2026,1,1,tzinfo=timezone.utc)
        self.key=b'public-fixture-only-not-real'
        self.payload={'instrument':'BTC/USD','price':100,'source_event':'synthetic'}
        self.receipt={'schema_version':1,'receipt_id':'fixture-23','provider_id':'fixture-provider','key_id':'v1','instrument':'BTC/USD','observed_at':self.now.isoformat(),'price':100,'content_digest':hashlib.sha256(canonical(self.payload)).hexdigest()}
        self.order={'order_id':'order-23','instrument':'BTC/USD','price':100}
        self.risk={'order_id':'order-23','ledger_version':4,'allow':True}
        self.trust={'fixture-provider':{'v1':{'state':'active','key':self.key}}}

    def tearDown(self):self.tmp.cleanup()

    def check(self,**updates):
        args=dict(receipt=self.receipt,signature=fixture_sign(self.key,self.receipt),trust=self.trust,now=self.now,payload=self.payload,order=self.order,ledger_version=4,risk=self.risk,registry=self.registry,halted=False)
        args.update(updates)
        return fixture_pipeline(**args)

    def test_valid_fixture_once(self):
        self.assertTrue(self.check());self.assertFalse(self.check())
    def test_restart_replay(self):
        self.assertTrue(self.check());self.registry=DurableReplayRegistry(self.db);self.assertFalse(self.check())
    def test_parallel_one_winner(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p:
            results=list(p.map(lambda _:self.check(),range(12)))
        self.assertEqual(results.count(True),1)
    def test_payload_tamper(self):self.assertFalse(self.check(payload={**self.payload,'price':101}))
    def test_signed_digest_tamper(self):self.assertFalse(self.check(receipt={**self.receipt,'content_digest':'0'*64}))
    def test_unknown_provider(self):self.assertFalse(self.check(trust={}))
    def test_revoked_key(self):self.assertFalse(self.check(trust={'fixture-provider':{'v1':{'state':'revoked','key':self.key}}}))
    def test_halted(self):self.assertFalse(self.check(halted=True))
    def test_risk_denied(self):self.assertFalse(self.check(risk={**self.risk,'allow':False}))
    def test_ledger_mismatch(self):self.assertFalse(self.check(ledger_version=5))
    def test_order_mismatch(self):self.assertFalse(self.check(order={**self.order,'price':99}))
    def test_stale(self):self.assertFalse(self.check(now=self.now+timedelta(seconds=121)))
    def test_bad_signature(self):self.assertFalse(self.check(signature='0'*64))

if __name__=='__main__':unittest.main()
