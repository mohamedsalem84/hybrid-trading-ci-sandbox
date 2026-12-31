"""Synthetic-only composed quote, risk, and durable replay gate; no execution."""
from public_contract.phase_nineteen_binding import binding_gate
from public_contract.phase_eighteen_registry import DurableReplayRegistry, SyntheticKeyPolicy
import hashlib


def evaluate_fixture(*, registry, policy, quote, signature, provider_id, pinned_keys, order, ledger_version, risk_decision, evidence_id, halted=True):
    """Validate before consuming replay evidence. Returns test-only boolean."""
    if halted or not policy.allows(provider_id) or not policy.allows('fixture-verifier'):
        return False
    if not binding_gate(quote=quote, signature=signature, provider_id=provider_id, pinned_keys=pinned_keys, order=order, ledger_version=ledger_version, risk_decision=risk_decision, halted=halted):
        return False
    from public_contract.phase_nineteen_binding import canonical
    digest = hashlib.sha256(canonical(quote)).hexdigest()
    return registry.consume(evidence_id, digest)
