import unittest
from public_contract.quote_boundary import ExternalQuoteProvenance, QuoteProvenanceUnavailable


class ProvenanceBoundaryTests(unittest.TestCase):
    def test_untrusted_claims_fail_closed(self):
        records = [None, {}, {'trusted': True}, {'verified': True},
                   {'provider_authenticated': True}, {'signature_valid': True},
                   {'source': 'example', 'price': 100}, {'price': -1},
                   {'instrument': 'BTC/USD', 'observed_at': '2099-01-01T00:00:00Z'}]
        verifier = ExternalQuoteProvenance()
        for record in records:
            with self.subTest(record=record):
                with self.assertRaisesRegex(QuoteProvenanceUnavailable, 'PROVIDER_AUTHENTICATION_NOT_DEPLOYED'):
                    verifier.verify(record, instrument='BTC/USD', observed_at='2026-12-31T00:00:00Z')

    def test_repeated_requests_never_authorize(self):
        verifier = ExternalQuoteProvenance()
        for _ in range(3):
            with self.assertRaises(QuoteProvenanceUnavailable):
                verifier.verify({'verified': True}, instrument='XAU/USD', observed_at=None)


if __name__ == '__main__':
    unittest.main()
