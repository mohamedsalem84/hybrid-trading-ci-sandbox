"""Public synthetic Issue18 contract: provider metadata cannot authorize trading."""
import unittest

class ProviderNotAuthenticated(PermissionError):
    pass

class SyntheticProviderBoundary:
    def verify(self, record, *, instrument, observed_at):
        raise ProviderNotAuthenticated('INDEPENDENT_PROVIDER_AUTHENTICATION_NOT_DEPLOYED')

def authorize_receipt(*args, **kwargs):
    raise ProviderNotAuthenticated('PROVIDER_RECEIPT_NOT_AUTHORIZED')

class ProviderBoundaryTests(unittest.TestCase):
    def test_forged_source_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            SyntheticProviderBoundary().verify({'source_id':'coingecko','trusted':True},instrument='BTC',observed_at='fixture')
    def test_forged_signature_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            SyntheticProviderBoundary().verify({'source_id':'metalcharts','signature':'fixture','verified':True},instrument='XAUUSD',observed_at='fixture')
    def test_missing_record_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            SyntheticProviderBoundary().verify(None,instrument='ETH',observed_at=None)
    def test_unknown_source_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            SyntheticProviderBoundary().verify({'source_id':'unknown'},instrument='BTC',observed_at='fixture')
    def test_modified_price_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            SyntheticProviderBoundary().verify({'source_id':'coingecko','price':'999'},instrument='BTC',observed_at='fixture')
    def test_receipt_claim_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            authorize_receipt({'source_id':'coingecko','trusted_for_trading':True})
    def test_boolean_override_denied(self):
        with self.assertRaises(ProviderNotAuthenticated):
            authorize_receipt(verified=True, allow_paper=True)
    def test_repeated_attempts_never_authorize(self):
        for _ in range(5):
            with self.assertRaises(ProviderNotAuthenticated):
                authorize_receipt({'source_id':'coingecko'})

if __name__ == '__main__': unittest.main()
