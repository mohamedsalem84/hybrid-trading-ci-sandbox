"""Synthetic external witness fixture: separate files, no real trust anchor."""
import json
import os
import tempfile
from public_contract.phase_twenty_five_durable_trust import DurableTrust

class FixtureWitness:
    def __init__(self,path):
        self.path=path

    def read(self):
        try:
            with open(self.path,encoding='utf-8') as f:
                value=json.load(f)
            return value if type(value) is int and value>=0 else None
        except (OSError,ValueError,TypeError):
            return None

    def advance(self,epoch):
        if type(epoch) is not int or epoch<0:return False
        current=self.read()
        if current is not None and epoch<current:return False
        directory=os.path.dirname(os.path.abspath(self.path))
        fd,tmp=tempfile.mkstemp(prefix='.witness-',dir=directory)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                json.dump(epoch,f);f.flush();os.fsync(f.fileno())
            os.replace(tmp,self.path)
            return True
        finally:
            if os.path.exists(tmp):os.unlink(tmp)


def witness_gate(trust,witness,role,identity,key_id):
    """Fail closed when witness unavailable or DB epoch differs from witness."""
    floor=witness.read()
    return floor is not None and trust.epoch()==floor and trust.permits(role,identity,key_id,floor)
