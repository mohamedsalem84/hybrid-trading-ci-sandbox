"""Synthetic internal state-machine only. Never connects to real orders or broker.

The test fixture's bootstrap is not a trusted approval issuer and must not be
used as a production authorization path.
"""
import sqlite3


class Denied(PermissionError):
    pass


def connect(path):
    db = sqlite3.connect(path, timeout=5, isolation_level=None)
    db.execute('PRAGMA busy_timeout=5000')
    db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), halted INTEGER NOT NULL)')
    db.execute('INSERT OR IGNORE INTO state VALUES (1,1)')
    db.execute('CREATE TABLE IF NOT EXISTS approvals (token TEXT PRIMARY KEY, order_id TEXT NOT NULL, evidence_id TEXT NOT NULL UNIQUE, ledger_version INTEGER NOT NULL, consumed INTEGER NOT NULL DEFAULT 0)')
    return db


def fixture_seed(db, token, order_id, evidence_id, ledger_version):
    """Test-only seed, not a production issuer."""
    db.execute('INSERT INTO approvals VALUES (?,?,?,?,0)', (token, order_id, evidence_id, ledger_version))


def claim(db, token, order_id, evidence_id, ledger_version, *, simulate_crash=False):
    db.execute('BEGIN IMMEDIATE')
    try:
        if db.execute('SELECT halted FROM state WHERE id=1').fetchone() != (0,):
            raise Denied('HALTED')
        changed = db.execute('UPDATE approvals SET consumed=1 WHERE token=? AND order_id=? AND evidence_id=? AND ledger_version=? AND consumed=0', (token, order_id, evidence_id, ledger_version)).rowcount
        if changed != 1:
            raise Denied('INVALID_OR_REPLAYED')
        if simulate_crash:
            raise RuntimeError('SIMULATED_CRASH')
        db.execute('COMMIT')
        return True
    except BaseException:
        db.execute('ROLLBACK')
        raise


def halt(db):
    db.execute('BEGIN IMMEDIATE')
    try:
        db.execute('UPDATE state SET halted=1 WHERE id=1')
        db.execute('COMMIT')
    except BaseException:
        db.execute('ROLLBACK')
        raise
