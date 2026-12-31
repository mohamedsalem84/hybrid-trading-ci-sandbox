import sqlite3
import unittest
from public_contract.approval_gate import initialize, issue, consume, ApprovalDenied


class ApprovalGateTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        initialize(self.db)
        self.kw = dict(approval_id='a1', order_id='o1', instrument='BTC/USD', side='BUY', quantity=1, price_cents=10000, evidence_id='q1', ledger_version=1)

    def tearDown(self):
        self.db.close()

    def test_default_halted(self):
        self.assertEqual(self.db.execute('SELECT halted FROM control WHERE id=1').fetchone(), (1,))

    def test_unverified_claims_denied(self):
        for claims in ({}, {'provenance_authenticated': True}, {'ledger_authenticated': True}, {'risk_approved': True}):
            with self.subTest(claims=claims), self.assertRaises(ApprovalDenied):
                issue(self.db, **self.kw, **claims)

    def test_even_caller_supplied_all_true_cannot_issue(self):
        with self.assertRaisesRegex(ApprovalDenied, 'TRUSTED_ISSUER_NOT_DEPLOYED'):
            issue(self.db, **self.kw, provenance_authenticated=True, ledger_authenticated=True, risk_approved=True)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM approvals').fetchone(), (0,))

    def test_forged_sqlite_row_cannot_authorize_settlement(self):
        self.db.execute('INSERT INTO approvals VALUES (?,?,?,?,?,?,?,?,0)', tuple(self.kw[k] for k in ('approval_id','order_id','instrument','side','quantity','price_cents','evidence_id','ledger_version')))
        self.db.commit()
        with self.assertRaisesRegex(ApprovalDenied, 'SETTLEMENT_DISABLED'):
            consume(self.db, **self.kw)

    def test_order_binding_mutations_all_denied(self):
        for key, value in [('order_id','o2'), ('instrument','ETH/USD'), ('side','SELL'), ('quantity',2), ('price_cents',9999), ('evidence_id','q2'), ('ledger_version',2)]:
            args = dict(self.kw, **{key: value})
            with self.subTest(key=key), self.assertRaises(ApprovalDenied):
                consume(self.db, **args)

    def test_restart_does_not_enable_approval(self):
        with self.assertRaises(ApprovalDenied):
            consume(self.db, **self.kw)
        self.assertEqual(self.db.execute('SELECT halted FROM control WHERE id=1').fetchone(), (1,))


if __name__ == '__main__':
    unittest.main()
