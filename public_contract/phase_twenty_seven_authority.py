"""Synthetic third-boundary authority floor for dual rollback tests only."""
from public_contract.phase_twenty_six_witness import witness_gate

class FixtureAuthority:
    """Process-held monotonic floor; not durable, remote or authenticated."""
    def __init__(self):
        self._floor=0
        self.available=True

    def observe(self,epoch):
        if not self.available or type(epoch) is not int or epoch<self._floor:
            return False
        self._floor=epoch
        return True

    def floor(self):
        return self._floor if self.available else None


def authority_gate(trust,witness,authority,role,identity,key_id):
    floor=authority.floor()
    if floor is None or witness.read() is None:
        return False
    if trust.epoch()!=floor or witness.read()!=floor:
        return False
    return witness_gate(trust,witness,role,identity,key_id)
