"""Synthetic HMAC fixture for quote/ledger/risk binding. Not provider authentication."""
import hashlib
import hmac
import json


def canonical(payload):
    return json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def sign_fixture(secret, payload):
    return hmac.new(secret, canonical(payload), hashlib.sha256).hexdigest()


def verify_fixture(secret, payload, signature):
    if not isinstance(signature, str) or len(signature) != 64:
        return False
    try:
        return hmac.compare_digest(sign_fixture(secret, payload), signature)
    except (TypeError, ValueError):
        return False


def binding_gate(*, quote, signature, provider_id, pinned_keys, order, ledger_version, risk_decision, halted=True):
    """Fail closed and return fixture-only acceptance, never a trading approval."""
    if halted or not isinstance(quote, dict) or not isinstance(order, dict) or not isinstance(risk_decision, dict):
        return False
    key = pinned_keys.get(provider_id)
    if not isinstance(key, bytes) or not key or quote.get('provider_id') != provider_id:
        return False
    if not verify_fixture(key, quote, signature):
        return False
    required = ('asset', 'side', 'quantity', 'price', 'order_id')
    if any(quote.get(k) != order.get(k) for k in required):
        return False
    if not isinstance(ledger_version, int) or isinstance(ledger_version, bool) or ledger_version < 0:
        return False
    if quote.get('ledger_version') != ledger_version or risk_decision.get('ledger_version') != ledger_version:
        return False
    if risk_decision.get('order_id') != order.get('order_id') or risk_decision.get('allow') is not True:
        return False
    return True
