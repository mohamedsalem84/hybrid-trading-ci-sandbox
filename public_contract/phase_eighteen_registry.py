"""Synthetic-only durable evidence registry. Never issues trading approvals."""
import sqlite3

SCHEMA = """CREATE TABLE IF NOT EXISTS consumed (evidence_id TEXT PRIMARY KEY, digest TEXT NOT NULL, consumed_at TEXT DEFAULT CURRENT_TIMESTAMP)"""

class DurableReplayRegistry:
    def __init__(self, path):
        self.path = path
        with sqlite3.connect(path) as db:
            db.execute(SCHEMA)

    def consume(self, evidence_id, digest):
        if not isinstance(evidence_id, str) or not evidence_id.strip() or not isinstance(digest, str) or len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            return False
        with sqlite3.connect(self.path, timeout=10, isolation_level=None) as db:
            try:
                db.execute('BEGIN IMMEDIATE')
                db.execute('INSERT INTO consumed(evidence_id, digest) VALUES (?, ?)', (evidence_id, digest))
                db.execute('COMMIT')
                return True
            except sqlite3.IntegrityError:
                db.execute('ROLLBACK')
                return False

class SyntheticKeyPolicy:
    """Key identifiers only. This policy does not authenticate real providers."""
    def __init__(self, active_ids=(), revoked_ids=()):
        self.active = set(active_ids)
        self.revoked = set(revoked_ids)

    def allows(self, key_id):
        return isinstance(key_id, str) and key_id in self.active and key_id not in self.revoked


def synthetic_gate(registry, policy, evidence_id, digest, provider_key_id, verifier_key_id, *, quote_verified=False, ledger_verified=False, risk_verified=False, halted=True):
    """Fail closed: exercise replay persistence without enabling execution."""
    if halted or not all((quote_verified, ledger_verified, risk_verified)):
        return False
    if not policy.allows(provider_key_id) or not policy.allows(verifier_key_id) or provider_key_id == verifier_key_id:
        return False
    return registry.consume(evidence_id, digest)
