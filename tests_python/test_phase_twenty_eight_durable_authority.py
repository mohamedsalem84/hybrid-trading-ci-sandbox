import concurrent.futures
import os
import shutil
import tempfile
import unittest
from public_contract.phase_twenty_five_durable_trust import DurableTrust
from public_contract.phase_twenty_six_witness import FixtureWitness
from public_contract.phase_twenty_eight_durable_authority import FixtureDurableAuthority,durable_authority_gate

class Phase28Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=self.tmp.name
        self.db=os.path.join(root,'trust.db');self.wpath=os.path.join(root,'witness.json');self.apath=os.path.join(root,'authority.db')
        self.old_db=os.path.join(root,'old-trust.db');self.old_w=os.path.join(root,'old-witness.json')
        self.trust=DurableTrust(self.db);self.witness=FixtureWitness(self.wpath);self.authority=FixtureDurableAuthority(self.apath)
        self.assertTrue(self.trust.add('provider','fixture','v1'))
        self.assertTrue(self.witness.advance(self.trust.epoch()))
        self.assertTrue(self.authority.advance(self.trust.epoch()))
    def tearDown(self):self.tmp.cleanup()
    def gate(self,key='v1'):return durable_authority_gate(self.trust,self.witness,self.authority,'provider','fixture',key)
    def revoke(self):
        self.assertTrue(self.trust.revoke('provider','fixture','v1'))
        self.assertTrue(self.witness.advance(self.trust.epoch()))
        self.assertTrue(self.authority.advance(self.trust.epoch()))
    def test_initial(self):self.assertTrue(self.gate())
    def test_restart_persists(self):
        self.authority=FixtureDurableAuthority(self.apath);self.assertTrue(self.gate())
    def test_dual_rollback_after_restart(self):
        shutil.copy2(self.db,self.old_db);shutil.copy2(self.wpath,self.old_w)
        self.revoke();self.authority=FixtureDurableAuthority(self.apath)
        shutil.copy2(self.old_db,self.db);shutil.copy2(self.old_w,self.wpath)
        self.trust=DurableTrust(self.db);self.assertFalse(self.gate())
    def test_revocation_after_restart(self):
        self.revoke();self.authority=FixtureDurableAuthority(self.apath);self.assertFalse(self.gate())
    def test_abort_does_not_advance(self):
        floor=self.authority.read();self.assertFalse(self.authority.advance(floor+1,simulate_abort=True));self.assertEqual(self.authority.read(),floor)
    def test_monotonic_floor(self):self.assertFalse(self.authority.advance(0))
    def test_unanchored_db_update(self):self.trust.add('provider','fixture','v2');self.assertFalse(self.gate())
    def test_unanchored_witness_update(self):self.witness.advance(2);self.assertFalse(self.gate())
    def test_missing_witness(self):os.remove(self.wpath);self.assertFalse(self.gate())
    def test_unknown_key(self):self.assertFalse(self.gate('other'))
    def test_rotation(self):
        self.revoke();self.trust.add('provider','fixture','v2');self.witness.advance(self.trust.epoch());self.authority.advance(self.trust.epoch())
        self.assertFalse(self.gate());self.assertTrue(self.gate('v2'))
    def test_concurrent_authority_advance(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(lambda _:self.authority.advance(2),range(8)))
        self.assertTrue(all(results));self.assertEqual(self.authority.read(),2)
    def test_invalid_epoch(self):self.assertFalse(self.authority.advance(-1))

if __name__=='__main__':unittest.main()
