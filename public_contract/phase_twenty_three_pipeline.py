"""Synthetic-only receipt -> payload digest -> risk -> replay contract."""
import hashlib
from public_contract.phase_twenty_two_receipt import canonical, verify_receipt
from public_contract.phase_eighteen_registry import DurableReplayRegistry


def fixture_pipeline(*, receipt, signature, trust, now, payload, order, ledger_version, risk, registry, halted=True):
    """Test-only boolean. Never an approval or trading instruction."""
    if halted or not isinstance(payload, dict) or not isinstance(order, dict) or not isinstance(risk, dict):
        return False
    if not verify_receipt(receipt, signature, trust, now):
        return False
    try:
        if hashlib.sha256(canonical(payload)).hexdigest() != receipt['content_digest']:
            return False
        if payload.get('instrument') != receipt['instrument'] or payload.get('price') != receipt['price']:
            return False
        if any(order.get(k) != payload.get(k) for k in ('instrument','price')):
            return False
        if not isinstance(ledger_version, int) or isinstance(ledger_version, bool) or ledger_version < 0:
            return False
        if risk.get('allow') is not True or risk.get('order_id') != order.get('order_id') or risk.get('ledger_version') != ledger_version:
            return False
        if not isinstance(receipt.get('receipt_id'), str):
            return False
        return registry.consume(receipt['receipt_id'], hashlib.sha256(canonical(receipt)).hexdigest())
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
