"""Synthetic signed quote receipt contract. No real provider trust or trading."""
import hashlib
import hmac
import json
from datetime import datetime, timezone

FIELDS = ('schema_version', 'receipt_id', 'provider_id', 'key_id', 'instrument', 'observed_at', 'price', 'content_digest')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def fixture_sign(key, receipt):
    return hmac.new(key, canonical(receipt), hashlib.sha256).hexdigest()


def verify_receipt(receipt, signature, trust, now, *, max_age_seconds=120):
    """Trust maps provider IDs to fixture key records; not real provider authentication."""
    if not isinstance(receipt, dict) or set(receipt) != set(FIELDS) or receipt.get('schema_version') != 1:
        return False
    if any(not isinstance(receipt[k], str) or not receipt[k] for k in ('receipt_id','provider_id','key_id','instrument','observed_at','content_digest')):
        return False
    if type(receipt['price']) not in (int,float) or not (0 < receipt['price'] < float('inf')):
        return False
    if not isinstance(receipt['content_digest'], str) or len(receipt['content_digest']) != 64 or any(c not in '0123456789abcdef' for c in receipt['content_digest']):
        return False
    if not isinstance(now, datetime) or now.tzinfo is None:
        return False
    try:
        observed = datetime.fromisoformat(receipt['observed_at'].replace('Z','+00:00'))
        if observed.tzinfo is None:
            return False
        age = (now.astimezone(timezone.utc)-observed.astimezone(timezone.utc)).total_seconds()
        if not 0 <= age <= max_age_seconds:
            return False
        record = trust.get(receipt['provider_id'], {}).get(receipt['key_id'])
        if not isinstance(record, dict) or record.get('state') != 'active' or not isinstance(record.get('key'), bytes):
            return False
        if not isinstance(signature, str) or len(signature) != 64:
            return False
        return hmac.compare_digest(fixture_sign(record['key'],receipt), signature)
    except (ValueError, TypeError, OverflowError, KeyError):
        return False
