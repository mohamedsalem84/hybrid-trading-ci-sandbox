"""Synthetic fail-closed order/quote/ledger/risk contract; no trading or private code."""
import sqlite3


class ApprovalDenied(PermissionError):
    pass


def initialize(connection):
    connection.execute('CREATE TABLE IF NOT EXISTS approvals (id TEXT PRIMARY KEY, order_id TEXT NOT NULL, instrument TEXT NOT NULL, side TEXT NOT NULL, quantity INTEGER NOT NULL, price_cents INTEGER NOT NULL, evidence_id TEXT NOT NULL UNIQUE, ledger_version INTEGER NOT NULL, consumed INTEGER NOT NULL DEFAULT 0)')
    connection.execute('CREATE TABLE IF NOT EXISTS control (id INTEGER PRIMARY KEY CHECK(id=1), halted INTEGER NOT NULL)')
    connection.execute('INSERT OR IGNORE INTO control VALUES (1, 1)')
    connection.commit()


def issue(connection, *, approval_id, order_id, instrument, side, quantity, price_cents, evidence_id, ledger_version, provenance_authenticated=False, ledger_authenticated=False, risk_approved=False):
    # All public inputs are untrusted. Synthetic claims cannot authenticate providers or ledger issuers.
    if not (provenance_authenticated and ledger_authenticated and risk_approved):
        raise ApprovalDenied('UNVERIFIED_INPUT')
    raise ApprovalDenied('TRUSTED_ISSUER_NOT_DEPLOYED')


def consume(connection, *, approval_id, order_id, instrument, side, quantity, price_cents, evidence_id, ledger_version):
    # Never allow a public caller to authorize paper settlement; no trusted issuer is deployed.
    raise ApprovalDenied('SETTLEMENT_DISABLED')
