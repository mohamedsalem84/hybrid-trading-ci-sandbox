"""Public synthetic integration regression, never private implementation or authorization."""
import os
import tempfile
import unittest
from public_contract.quote_boundary import ExternalQuoteProvenance, QuoteProvenanceUnavailable
from public_contract.approval_gate import initialize, issue, consume, ApprovalDenied
from public_contract.synthetic_lifecycle import connect, fixture_seed, claim, Denied
import sqlite3


class CrossBoundaryIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = connect(os.path.join(self.tmp.name, 'synthetic.sqlite'))
        self.approval_db = sqlite3.connect(':memory:')
        initialize(self.approval_db)
        self.fields = dict(approval_id='a1', order_id='o1', instrument='BTC/USD', side='BUY', quantity=1, price_cents=10000, evidence_id='e1', ledger_version=1)

    def tearDown(self):
        self.db.close()
        self.approval_db.close()
        self.tmp.cleanup()

    def test_forged_quote_cannot_reach_approval(self):
        with self.assertRaises(QuoteProvenanceUnavailable):
            ExternalQuoteProvenance().verify({'verified': True, 'source': 'fake'}, instrument='BTC/USD', observed_at='2026-12-31T00:00:00Z')
        with self.assertRaises(ApprovalDenied):
            issue(self.approval_db, **self.fields)
        self.assertEqual(self.approval_db.execute('SELECT COUNT(*) FROM approvals').fetchone(), (0,))

    def test_all_caller_claims_true_still_denied(self):
        with self.assertRaisesRegex(ApprovalDenied, 'TRUSTED_ISSUER_NOT_DEPLOYED'):
            issue(self.approval_db, **self.fields, provenance_authenticated=True, ledger_authenticated=True, risk_approved=True)

    def test_fake_ledger_version_cannot_settle(self):
        with self.assertRaisesRegex(ApprovalDenied, 'SETTLEMENT_DISABLED'):
            consume(self.approval_db, **dict(self.fields, ledger_version=999))

    def test_direct_sqlite_injection_does_not_bypass_halt(self):
        fixture_seed(self.db, 't1', 'o1', 'e1', 1)
        with self.assertRaisesRegex(Denied, 'HALTED'):
            claim(self.db, 't1', 'o1', 'e1', 1)
        self.assertEqual(self.db.execute('SELECT consumed FROM approvals').fetchone(), (0,))

    def test_risk_or_price_change_cannot_authorize(self):
        for changes in ({'price_cents': 1}, {'quantity': 999}, {'side': 'SELL'}, {'evidence_id': 'e2'}):
            with self.subTest(changes=changes), self.assertRaises(ApprovalDenied):
                consume(self.approval_db, **dict(self.fields, **changes))

    def test_no_paper_settlement_after_repeated_attempts(self):
        for _ in range(3):
            with self.assertRaises(ApprovalDenied):
                consume(self.approval_db, **self.fields)
        self.assertEqual(self.approval_db.execute('SELECT COUNT(*) FROM approvals').fetchone(), (0,))


if __name__ == '__main__':
    unittest.main()
