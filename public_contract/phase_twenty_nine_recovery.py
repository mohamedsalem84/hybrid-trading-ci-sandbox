"""Synthetic three-store recovery inspector; never repairs or authorizes trading."""
from public_contract.phase_twenty_eight_durable_authority import durable_authority_gate


def inspect_recovery(trust,witness,authority,role,identity,key_id):
    """Report consistency without auto-resuming or modifying any store."""
    te=trust.epoch()
    we=witness.read()
    ae=authority.read()
    if we is None or ae is None:
        return {'consistent':False,'reason':'missing_or_invalid_witness','epoch':None}
    if not (te==we==ae):
        return {'consistent':False,'reason':'epoch_mismatch','epoch':None}
    if not durable_authority_gate(trust,witness,authority,role,identity,key_id):
        return {'consistent':False,'reason':'key_not_authorized','epoch':None}
    return {'consistent':True,'reason':'synthetic_consistency_only','epoch':te}
