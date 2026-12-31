import concurrent.futures
import hashlib
import os
import tempfile
import unittest
from public_contract.phase_eighteen_registry import DurableReplayRegistry, SyntheticKeyPolicy, synthetic_gate

DIGEST = hashlib.sha256(b'synthetic-fixture').hexdigest()

class Phase18Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, 'replay.sqlite')
        self.registry = DurableReplayRegistry(self.path)
        self.policy = SyntheticKeyPolicy(['provider-v1', 'verifier-v1'])

    def tearDown(self):
        self.tmp.cleanup()

    def gate(self, evidence='sample', **overrides):
        opts = dict(quote_verified=True, ledger_verified=True, risk_verified=True, halted=False)
        opts.update(overrides)
        return synthetic_gate(self.registry, self.policy, evidence, DIGEST, 'provider-v1', 'verifier-v1', **opts)

    def test_persistent_replay_rejected_after_reopen(self):
        self.assertTrue(self.gate())
        self.registry = DurableReplayRegistry(self.path)
        self.assertFalse(self.gate())

    def test_parallel_single_winner(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: self.gate(), range(16)))
        self.assertEqual(results.count(True), 1)

    def test_revoked_key_denied(self):
        self.policy.revoked.add('provider-v1')
        self.assertFalse(self.gate())

    def test_unknown_key_denied(self):
        self.policy.active.remove('verifier-v1')
        self.assertFalse(self.gate())

    def test_halt_denies_without_consumption(self):
        self.assertFalse(self.gate(halted=True))
        self.assertTrue(self.gate())

    def test_missing_proofs_denied(self):
        for name in ('quote_verified', 'ledger_verified', 'risk_verified'):
            self.assertFalse(self.gate(**{name: False}))
        self.assertTrue(self.gate())

    def test_bad_digest_denied(self):
        self.assertFalse(self.registry.consume('id', 'not-a-digest'))

    def test_same_key_for_two_roles_denied(self):
        self.assertFalse(synthetic_gate(self.registry, self.policy, 'id', DIGEST, 'provider-v1', 'provider-v1', quote_verified=True, ledger_verified=True, risk_verified=True, halted=False))

if __name__ == '__main__':
    unittest.main()
