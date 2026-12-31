import concurrent.futures
import os
import tempfile
import unittest
from public_contract.phase_eighteen_registry import DurableReplayRegistry, SyntheticKeyPolicy
from public_contract.phase_nineteen_binding import sign_fixture
from public_contract.phase_twenty_composed import evaluate_fixture

class Phase20Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=os.path.join(self.tmp.name,'registry.db')
        self.registry=DurableReplayRegistry(self.db)
        self.policy=SyntheticKeyPolicy(['fixture-provider','fixture-verifier'])
        self.secret=b'public-fixture-key-not-real'
        self.order={'asset':'ETH/USD','side':'buy','quantity':1,'price':200,'order_id':'fixture-order'}
        self.quote={**self.order,'provider_id':'fixture-provider','ledger_version':1}
        self.risk={'order_id':'fixture-order','ledger_version':1,'allow':True}

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, **changes):
        args=dict(registry=self.registry,policy=self.policy,quote=self.quote,signature=sign_fixture(self.secret,self.quote),provider_id='fixture-provider',pinned_keys={'fixture-provider':self.secret},order=self.order,ledger_version=1,risk_decision=self.risk,evidence_id='fixture-evidence',halted=False)
        args.update(changes)
        return evaluate_fixture(**args)

    def test_valid_fixture_once(self):
        self.assertTrue(self.check())
        self.assertFalse(self.check())

    def test_replay_after_restart(self):
        self.assertTrue(self.check())
        self.registry=DurableReplayRegistry(self.db)
        self.assertFalse(self.check())

    def test_parallel_one_winner(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            values=list(pool.map(lambda _:self.check(),range(12)))
        self.assertEqual(values.count(True),1)

    def test_halt_denies_without_consumption(self):
        self.assertFalse(self.check(halted=True))
        self.assertTrue(self.check())

    def test_tamper_denies_without_consumption(self):
        self.assertFalse(self.check(quote={**self.quote,'price':999}))
        self.assertTrue(self.check())

    def test_revoked_provider_denies(self):
        self.policy.revoked.add('fixture-provider')
        self.assertFalse(self.check())

    def test_revoked_verifier_denies(self):
        self.policy.revoked.add('fixture-verifier')
        self.assertFalse(self.check())

    def test_wrong_ledger_denies(self):
        self.assertFalse(self.check(ledger_version=2))

    def test_risk_denial_denies(self):
        self.assertFalse(self.check(risk_decision={**self.risk,'allow':False}))

    def test_unknown_provider_denies(self):
        self.assertFalse(self.check(pinned_keys={}))

if __name__=='__main__':
    unittest.main()
