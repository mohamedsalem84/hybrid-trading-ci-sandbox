import os
import shutil
import tempfile
import unittest
from public_contract.phase_twenty_five_durable_trust import DurableTrust
from public_contract.phase_twenty_six_witness import FixtureWitness
from public_contract.phase_twenty_seven_authority import FixtureAuthority,authority_gate

class Phase27Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=os.path.join(self.tmp.name,'trust.db');self.backup=os.path.join(self.tmp.name,'old.db')
        self.wpath=os.path.join(self.tmp.name,'witness.json');self.wbackup=os.path.join(self.tmp.name,'old-witness.json')
        self.trust=DurableTrust(self.db);self.witness=FixtureWitness(self.wpath);self.authority=FixtureAuthority()
        self.assertTrue(self.trust.add('provider','fixture','v1'))
        self.assertTrue(self.witness.advance(self.trust.epoch()))
        self.assertTrue(self.authority.observe(self.trust.epoch()))
    def tearDown(self):self.tmp.cleanup()
    def gate(self,key='v1'):return authority_gate(self.trust,self.witness,self.authority,'provider','fixture',key)
    def revoke_and_anchor(self):
        self.assertTrue(self.trust.revoke('provider','fixture','v1'))
        self.assertTrue(self.witness.advance(self.trust.epoch()))
        self.assertTrue(self.authority.observe(self.trust.epoch()))
    def test_initial(self):self.assertTrue(self.gate())
    def test_dual_rollback_detected(self):
        shutil.copy2(self.db,self.backup);shutil.copy2(self.wpath,self.wbackup)
        self.revoke_and_anchor()
        shutil.copy2(self.backup,self.db);shutil.copy2(self.wbackup,self.wpath)
        self.trust=DurableTrust(self.db)
        self.assertFalse(self.gate())
    def test_db_only_rollback(self):
        shutil.copy2(self.db,self.backup);self.revoke_and_anchor();shutil.copy2(self.backup,self.db)
        self.trust=DurableTrust(self.db);self.assertFalse(self.gate())
    def test_witness_only_rollback(self):
        shutil.copy2(self.wpath,self.wbackup);self.revoke_and_anchor();shutil.copy2(self.wbackup,self.wpath)
        self.assertFalse(self.gate())
    def test_missing_authority(self):self.authority.available=False;self.assertFalse(self.gate())
    def test_missing_witness(self):os.remove(self.wpath);self.assertFalse(self.gate())
    def test_authority_floor_no_regress(self):self.assertFalse(self.authority.observe(0))
    def test_revoked_key(self):self.revoke_and_anchor();self.assertFalse(self.gate())
    def test_rotation(self):
        self.revoke_and_anchor();self.trust.add('provider','fixture','v2')
        self.witness.advance(self.trust.epoch());self.authority.observe(self.trust.epoch())
        self.assertFalse(self.gate());self.assertTrue(self.gate('v2'))
    def test_unanchored_change(self):self.trust.add('provider','fixture','v2');self.assertFalse(self.gate())
    def test_unknown_key(self):self.assertFalse(self.gate('missing'))
    def test_authority_restart_loses_floor(self):
        self.revoke_and_anchor();self.authority=FixtureAuthority()
        self.assertFalse(self.gate())

if __name__=='__main__':unittest.main()
