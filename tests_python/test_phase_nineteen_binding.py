import copy
import unittest
from public_contract.phase_nineteen_binding import binding_gate, sign_fixture

class Phase19Tests(unittest.TestCase):
    def setUp(self):
        self.secret = b'fixture-only-not-a-production-secret'
        self.order = {'asset':'BTC/USD','side':'buy','quantity':1,'price':100,'order_id':'synthetic-1'}
        self.quote = {**self.order,'provider_id':'fixture-provider','ledger_version':3}
        self.risk = {'order_id':'synthetic-1','ledger_version':3,'allow':True}
        self.signature = sign_fixture(self.secret,self.quote)

    def check(self, **overrides):
        args = dict(quote=self.quote,signature=self.signature,provider_id='fixture-provider',pinned_keys={'fixture-provider':self.secret},order=self.order,ledger_version=3,risk_decision=self.risk,halted=False)
        args.update(overrides)
        return binding_gate(**args)

    def test_valid_fixture_only(self):
        self.assertTrue(self.check())

    def test_halt_blocks(self):
        self.assertFalse(self.check(halted=True))

    def test_tampered_quote_blocks(self):
        q=copy.deepcopy(self.quote);q['price']=101
        self.assertFalse(self.check(quote=q))

    def test_unknown_provider_blocks(self):
        self.assertFalse(self.check(pinned_keys={}))

    def test_wrong_key_blocks(self):
        self.assertFalse(self.check(pinned_keys={'fixture-provider':b'wrong'}))

    def test_wrong_order_blocks(self):
        o=copy.deepcopy(self.order);o['quantity']=2
        self.assertFalse(self.check(order=o))

    def test_ledger_version_blocks(self):
        self.assertFalse(self.check(ledger_version=4))

    def test_risk_denial_blocks(self):
        self.assertFalse(self.check(risk_decision={**self.risk,'allow':False}))

    def test_wrong_risk_order_blocks(self):
        self.assertFalse(self.check(risk_decision={**self.risk,'order_id':'other'}))

    def test_provider_claim_mismatch_blocks(self):
        self.assertFalse(self.check(provider_id='another'))

if __name__ == '__main__':
    unittest.main()
