import os
import shutil
import tempfile
import unittest
from public_contract.phase_twenty_five_durable_trust import DurableTrust
from public_contract.phase_twenty_six_witness import FixtureWitness,witness_gate

class Phase26Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=os.path.join(self.tmp.name,'trust.db');self.backup=os.path.join(self.tmp.name,'old.db')
        self.witness=FixtureWitness(os.path.join(self.tmp.name,'witness.json'))
        self.trust=DurableTrust(self.db)
        self.assertTrue(self.trust.add('provider','fixture','v1'))
        self.assertTrue(self.witness.advance(self.trust.epoch()))
    def tearDown(self):self.tmp.cleanup()
    def gate(self,key_id='v1'):return witness_gate(self.trust,self.witness,'provider','fixture',key_id)
    def test_initial(self):self.assertTrue(self.gate())
    def test_revocation_after_witness_update(self):
        self.trust.revoke('provider','fixture','v1');self.witness.advance(self.trust.epoch())
        self.assertFalse(self.gate())
    def test_full_database_rollback_detected(self):
        shutil.copy2(self.db,self.backup)
        self.trust.revoke('provider','fixture','v1');self.witness.advance(self.trust.epoch())
        shutil.copy2(self.backup,self.db);self.trust=DurableTrust(self.db)
        self.assertFalse(self.gate())
    def test_missing_witness_fails_closed(self):
        os.remove(self.witness.path);self.assertFalse(self.gate())
    def test_corrupt_witness_fails_closed(self):
        with open(self.witness.path,'w') as f:f.write('bad')
        self.assertFalse(self.gate())
    def test_stale_witness_fails_closed(self):
        self.trust.revoke('provider','fixture','v1')
        self.assertFalse(self.gate())
    def test_witness_cannot_move_backwards(self):self.assertFalse(self.witness.advance(0))
    def test_unknown_key(self):self.assertFalse(self.gate('unknown'))
    def test_reopen_persists(self):
        self.trust=DurableTrust(self.db);self.assertTrue(self.gate())
    def test_rotate_new_key(self):
        self.trust.revoke('provider','fixture','v1');self.trust.add('provider','fixture','v2')
        self.witness.advance(self.trust.epoch())
        self.assertFalse(self.gate());self.assertTrue(self.gate('v2'))
    def test_unwitnessed_add_fails_closed(self):
        self.trust.add('provider','fixture','v2');self.assertFalse(self.gate())
    def test_invalid_witness_epoch(self):self.assertFalse(self.witness.advance(-1))

if __name__=='__main__':unittest.main()
