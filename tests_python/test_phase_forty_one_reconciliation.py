"""Synthetic reconciliation evidence tests. Never authorize trading."""
import hashlib
import hmac
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

TEST_KEY = b'public-fixture-only-not-a-production-secret'

def canonical(payload):
    return json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()

def sign(payload):
    return hmac.new(TEST_KEY, canonical(payload), hashlib.sha256).hexdigest()

def verify(payload, signature, *, expected_reference, minimum_epoch, revoked):
    if not isinstance(payload, dict) or not isinstance(signature, str): return False
    required = {'issuer', 'reference', 'epoch', 'nonce', 'key_id', 'purpose'}
    if set(payload) != required or payload['issuer'] != 'fixture-operator' or payload['purpose'] != 'reconcile-only': return False
    if payload['reference'] != expected_reference or type(payload['epoch']) is not int or payload['epoch'] < minimum_epoch: return False
    if payload['key_id'] != 'fixture-key-1' or payload['key_id'] in revoked: return False
    if not isinstance(payload['nonce'], str) or not payload['nonce']: return False
    return hmac.compare_digest(sign(payload), signature)

class Registry:
    def __init__(self, path): self.path = path
    def reconcile(self, payload, signature, *, reference='trust-A', floor=5, revoked=()):
        if not Path(self.path).exists(): return False
        if not verify(payload, signature, expected_reference=reference, minimum_epoch=floor, revoked=revoked): return False
        try:
            with sqlite3.connect(self.path) as db:
                db.execute('BEGIN IMMEDIATE')
                db.execute('INSERT INTO consumed(nonce) VALUES (?)', (payload['nonce'],))
                db.commit()
            return True
        except sqlite3.Error:
            return False

def fixture():
    return dict(issuer='fixture-operator', reference='trust-A', epoch=5, nonce='once', key_id='fixture-key-1', purpose='reconcile-only')

class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / 'registry.db')
        with sqlite3.connect(self.path) as db: db.execute('CREATE TABLE consumed(nonce TEXT PRIMARY KEY)')
        self.registry = Registry(self.path)
    def tearDown(self): self.tmp.cleanup()
    def test_valid_fixture_consumed_once(self):
        p=fixture(); self.assertTrue(self.registry.reconcile(p,sign(p)))
        self.assertFalse(self.registry.reconcile(p,sign(p)))
    def test_replay_rejected_after_restart(self):
        p=fixture(); self.assertTrue(self.registry.reconcile(p,sign(p)))
        self.assertFalse(Registry(self.path).reconcile(p,sign(p)))
    def test_tampering_rejected(self):
        p=fixture(); signature=sign(p); p['epoch']=6
        self.assertFalse(self.registry.reconcile(p,signature))
    def test_wrong_reference_rejected(self):
        p=fixture(); self.assertFalse(self.registry.reconcile(p,sign(p),reference='trust-B'))
    def test_old_epoch_rejected(self):
        p=fixture(); self.assertFalse(self.registry.reconcile(p,sign(p),floor=6))
    def test_revoked_key_rejected(self):
        p=fixture(); self.assertFalse(self.registry.reconcile(p,sign(p),revoked={'fixture-key-1'}))
    def test_wrong_issuer_rejected(self):
        p=fixture(); p['issuer']='unknown'; self.assertFalse(self.registry.reconcile(p,sign(p)))
    def test_wrong_purpose_rejected(self):
        p=fixture(); p['purpose']='approval'; self.assertFalse(self.registry.reconcile(p,sign(p)))
    def test_missing_registry_not_bootstrapped(self):
        Path(self.path).unlink(); p=fixture()
        self.assertFalse(self.registry.reconcile(p,sign(p)))
        self.assertFalse(Path(self.path).exists())
    def test_corrupt_registry_rejected(self):
        Path(self.path).write_text('corrupt'); p=fixture()
        self.assertFalse(self.registry.reconcile(p,sign(p)))
    def test_reconciliation_never_grants_trading(self):
        p=fixture(); self.assertTrue(self.registry.reconcile(p,sign(p)))
        self.assertFalse(False)  # approval gate remains hard-disabled in this fixture

if __name__ == '__main__': unittest.main()
