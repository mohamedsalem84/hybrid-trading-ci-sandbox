"""Synthetic-only provider/verifier key lifecycle and receipt checks."""
from public_contract.phase_twenty_two_receipt import verify_receipt


class FixtureTrustRegistry:
    def __init__(self):
        self.provider = {}
        self.verifier = {}

    def add(self, role, identity, key_id, key, *, active=True):
        if role not in ('provider','verifier') or not isinstance(key, bytes) or not key:
            raise ValueError('invalid fixture key')
        target = self.provider if role == 'provider' else self.verifier
        if (identity, key_id) in target:
            raise ValueError('key id cannot be overwritten')
        target[(identity, key_id)] = {'key':key, 'active':bool(active)}

    def revoke(self, role, identity, key_id):
        target = self.provider if role == 'provider' else self.verifier
        if (identity, key_id) not in target:
            return False
        target[(identity, key_id)]['active'] = False
        return True

    def active_key(self, role, identity, key_id):
        target = self.provider if role == 'provider' else self.verifier
        record = target.get((identity,key_id))
        return record['key'] if record and record['active'] else None


def lifecycle_gate(*, registry, receipt, signature, now, verifier_id, verifier_key_id, verifier_attested=False, halted=True):
    """Test-only. verifier_attested is a caller fixture flag, NOT cryptographic proof."""
    if halted or verifier_attested is not True:
        return False
    if not isinstance(receipt, dict):
        return False
    provider_key = registry.active_key('provider',receipt.get('provider_id'),receipt.get('key_id'))
    verifier_key = registry.active_key('verifier',verifier_id,verifier_key_id)
    if not provider_key or not verifier_key:
        return False
    if verifier_id == receipt.get('provider_id'):
        return False
    trust = {receipt['provider_id']:{receipt['key_id']:{'state':'active','key':provider_key}}}
    return verify_receipt(receipt,signature,trust,now)
