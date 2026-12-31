import os
import unittest
from public_contract.synthetic_quote_attestation import mac, verify_and_attest, verify_envelope, EvidenceRejected


class AttestationTests(unittest.TestCase):
    def setUp(self):
        self.provider_key = os.urandom(32)
        self.verifier_key = os.urandom(32)
        self.receipt = dict(provider_id='fixture-provider', instrument_id='BTC/USD', price=100.0,
                            observed_at='2026-12-31T09:00:00Z', received_at='2026-12-31T09:00:01Z', evidence_id='nonce-1')
        self.used = set()

    def attest(self, receipt=None, provider_mac=None, **kwargs):
        r = self.receipt if receipt is None else receipt
        sig = mac(self.provider_key, r) if provider_mac is None else provider_mac
        options = dict(provider_keys={'fixture-provider': self.provider_key}, verifier_key=self.verifier_key,
                       verifier_key_id='test-verifier-1', expected_instrument='BTC/USD', now='2026-12-31T09:00:30Z', used_ids=self.used)
        options.update(kwargs)
        return verify_and_attest(r, sig, **options)

    def test_valid_synthetic_receipt_attested_without_trading(self):
        result = self.attest()
        self.assertTrue(verify_envelope(result, verifier_keys={'test-verifier-1': self.verifier_key}, expected_instrument='BTC/USD'))
        self.assertFalse(result['trading_enabled'])

    def test_modified_price_rejected(self):
        modified = dict(self.receipt, price=999)
        with self.assertRaisesRegex(EvidenceRejected, 'BAD_PROVIDER_MAC'):
            self.attest(modified, mac(self.provider_key, self.receipt))

    def test_unknown_provider_rejected(self):
        with self.assertRaisesRegex(EvidenceRejected, 'UNKNOWN_PROVIDER'):
            self.attest(dict(self.receipt, provider_id='unknown'))

    def test_future_and_stale_rejected(self):
        for changes in (dict(observed_at='2027-01-01T00:00:00Z'), dict(observed_at='2026-12-30T00:00:00Z')):
            with self.subTest(changes=changes), self.assertRaises(EvidenceRejected):
                self.attest(dict(self.receipt, **changes))

    def test_wrong_instrument_rejected(self):
        with self.assertRaisesRegex(EvidenceRejected, 'WRONG_INSTRUMENT'):
            self.attest(dict(self.receipt, instrument_id='ETH/USD'))

    def test_replay_rejected(self):
        self.attest()
        with self.assertRaisesRegex(EvidenceRejected, 'REPLAY'):
            self.attest()

    def test_modified_envelope_rejected(self):
        result = self.attest()
        result['envelope']['price'] = 1
        with self.assertRaisesRegex(EvidenceRejected, 'BAD_VERIFIER_MAC'):
            verify_envelope(result, verifier_keys={'test-verifier-1': self.verifier_key}, expected_instrument='BTC/USD')

    def test_unknown_verifier_key_rejected(self):
        result = self.attest()
        with self.assertRaisesRegex(EvidenceRejected, 'UNKNOWN_KEY_OR_ASSET'):
            verify_envelope(result, verifier_keys={'another-key': self.verifier_key}, expected_instrument='BTC/USD')

    def test_trading_cannot_be_enabled(self):
        result = self.attest()
        result['trading_enabled'] = True
        with self.assertRaisesRegex(EvidenceRejected, 'TRADING_DISABLED'):
            verify_envelope(result, verifier_keys={'test-verifier-1': self.verifier_key}, expected_instrument='BTC/USD')

    def test_invalid_price_rejected(self):
        for price in (0, -1, float('nan'), True):
            with self.subTest(price=price), self.assertRaises(EvidenceRejected):
                self.attest(dict(self.receipt, price=price))


if __name__ == '__main__':
    unittest.main()
