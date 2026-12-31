"""Synthetic two-boundary HMAC contract. NOT real provider authentication.

All keys are generated in tests, never stored here. Provider keys are a fixture
assumption, not evidence of a commercial provider identity. No trading API.
"""
import hashlib
import hmac
import json
import math
from datetime import datetime, timezone


class EvidenceRejected(PermissionError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def mac(key, payload):
    return hmac.new(key, canonical(payload), hashlib.sha256).hexdigest()


def _time(value):
    if not isinstance(value, str) or not value.endswith('Z'):
        raise EvidenceRejected('INVALID_TIME')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise EvidenceRejected('INVALID_TIME') from exc
    if parsed.tzinfo is None:
        raise EvidenceRejected('INVALID_TIME')
    return parsed


def verify_and_attest(receipt, provider_mac, *, provider_keys, verifier_key, verifier_key_id, expected_instrument, now, used_ids, max_age_seconds=120):
    if not isinstance(receipt, dict) or not isinstance(provider_mac, str):
        raise EvidenceRejected('MISSING_RECEIPT')
    required = {'provider_id', 'instrument_id', 'price', 'observed_at', 'received_at', 'evidence_id'}
    if set(receipt) != required:
        raise EvidenceRejected('SCHEMA_MISMATCH')
    provider = receipt['provider_id']
    if not isinstance(provider, str) or provider not in provider_keys:
        raise EvidenceRejected('UNKNOWN_PROVIDER')
    if not hmac.compare_digest(mac(provider_keys[provider], receipt), provider_mac):
        raise EvidenceRejected('BAD_PROVIDER_MAC')
    if receipt['instrument_id'] != expected_instrument or not isinstance(expected_instrument, str):
        raise EvidenceRejected('WRONG_INSTRUMENT')
    price = receipt['price']
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price <= 0:
        raise EvidenceRejected('INVALID_PRICE')
    evidence_id = receipt['evidence_id']
    if not isinstance(evidence_id, str) or not evidence_id or evidence_id in used_ids:
        raise EvidenceRejected('REPLAY')
    observed, received, current = _time(receipt['observed_at']), _time(receipt['received_at']), _time(now)
    if observed > received or received > current or (current - observed).total_seconds() > max_age_seconds:
        raise EvidenceRejected('STALE_OR_FUTURE')
    if not isinstance(verifier_key_id, str) or not verifier_key_id or not isinstance(verifier_key, bytes):
        raise EvidenceRejected('INVALID_VERIFIER')
    envelope = {'version': 1, 'source_id': provider, 'instrument_id': expected_instrument,
                'price': price, 'observed_at': receipt['observed_at'], 'received_at': receipt['received_at'],
                'evidence_id': evidence_id, 'provider_receipt_digest': hashlib.sha256(canonical(receipt)).hexdigest(),
                'verifier_key_id': verifier_key_id}
    signature = mac(verifier_key, envelope)
    # This is in-memory replay tracking only, not a durable atomic registry.
    used_ids.add(evidence_id)
    return {'envelope': envelope, 'verifier_mac': signature, 'trading_enabled': False}


def verify_envelope(attested, *, verifier_keys, expected_instrument):
    if not isinstance(attested, dict) or not isinstance(attested.get('envelope'), dict):
        raise EvidenceRejected('MISSING_ENVELOPE')
    envelope = attested['envelope']
    key_id = envelope.get('verifier_key_id')
    if key_id not in verifier_keys or envelope.get('instrument_id') != expected_instrument:
        raise EvidenceRejected('UNKNOWN_KEY_OR_ASSET')
    if not isinstance(attested.get('verifier_mac'), str) or not hmac.compare_digest(mac(verifier_keys[key_id], envelope), attested['verifier_mac']):
        raise EvidenceRejected('BAD_VERIFIER_MAC')
    if attested.get('trading_enabled') is not False:
        raise EvidenceRejected('TRADING_DISABLED')
    return True
