import os
import tempfile
import unittest
from public_contract.phase_twenty_five_durable_trust import DurableTrust
from public_contract.phase_twenty_six_witness import FixtureWitness
from public_contract.phase_twenty_eight_durable_authority import FixtureDurableAuthority
from public_contract.phase_twenty_nine_recovery import inspect_recovery

class Phase29Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=self.tmp.name
        self.tpath=os.path.join(root,'trust.db');self.wpath=os.path.join(root,'witness.json');self.apath=os.path.join(root,'authority.db')
        self.trust=DurableTrust(self.tpath);self.witness=FixtureWitness(self.wpath);self.authority=FixtureDurableAuthority(self.apath)
        self.trust.add('provider','fixture','v1');self.witness.advance(1);self.authority.advance(1)
    def tearDown(self):self.tmp.cleanup()
    def result(self,key='v1'):return inspect_recovery(self.trust,self.witness,self.authority,'provider','fixture',key)
    def test_initial_consistent(self):self.assertTrue(self.result()['consistent'])
    def test_trust_only_update_denied(self):
        self.trust.revoke('provider','fixture','v1');self.assertFalse(self.result()['consistent'])
    def test_trust_and_witness_only_denied(self):
        self.trust.revoke('provider','fixture','v1');self.witness.advance(2);self.assertFalse(self.result()['consistent'])
    def test_trust_and_authority_only_denied(self):
        self.trust.revoke('provider','fixture','v1');self.authority.advance(2);self.assertFalse(self.result()['consistent'])
    def test_witness_only_denied(self):
        self.witness.advance(2);self.assertFalse(self.result()['consistent'])
    def test_authority_only_denied(self):
        self.authority.advance(2);self.assertFalse(self.result()['consistent'])
    def test_restart_partial_denied(self):
        self.trust.revoke('provider','fixture','v1');self.witness.advance(2)
        self.trust=DurableTrust(self.tpath);self.authority=FixtureDurableAuthority(self.apath)
        self.assertFalse(self.result()['consistent'])
    def test_missing_witness_denied(self):
        os.remove(self.wpath);self.assertFalse(self.result()['consistent'])
    def test_key_revoked_all_synced_denied(self):
        self.trust.revoke('provider','fixture','v1');self.witness.advance(2);self.authority.advance(2)
        self.assertFalse(self.result()['consistent'])
    def test_rotated_key_all_synced(self):
        self.trust.revoke('provider','fixture','v1');self.trust.add('provider','fixture','v2')
        self.witness.advance(3);self.authority.advance(3)
        self.assertTrue(self.result('v2')['consistent'])
    def test_unknown_key_denied(self):self.assertFalse(self.result('unknown')['consistent'])
    def test_read_only_inspection(self):
        before=(self.trust.epoch(),self.witness.read(),self.authority.read())
        self.result();self.assertEqual(before,(self.trust.epoch(),self.witness.read(),self.authority.read()))
    def test_no_auto_repair(self):
        self.trust.revoke('provider','fixture','v1');self.result()
        self.assertEqual(self.witness.read(),1);self.assertEqual(self.authority.read(),1)

if __name__=='__main__':unittest.main()
