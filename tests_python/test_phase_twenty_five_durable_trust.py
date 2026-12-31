import concurrent.futures
import os
import tempfile
import unittest
from public_contract.phase_twenty_five_durable_trust import DurableTrust

class Phase25Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=os.path.join(self.tmp.name,'trust.db')
        self.trust=DurableTrust(self.path)
        self.assertTrue(self.trust.add('provider','fixture','v1'))
    def tearDown(self):self.tmp.cleanup()
    def test_initial(self):self.assertTrue(self.trust.permits('provider','fixture','v1',1))
    def test_revoked_after_restart(self):
        self.assertTrue(self.trust.revoke('provider','fixture','v1'))
        self.trust=DurableTrust(self.path)
        self.assertFalse(self.trust.permits('provider','fixture','v1',1))
    def test_no_readd_revoked_id(self):
        self.trust.revoke('provider','fixture','v1')
        self.assertFalse(self.trust.add('provider','fixture','v1'))
    def test_rotation_new_id(self):
        self.trust.revoke('provider','fixture','v1');self.assertTrue(self.trust.add('provider','fixture','v2'))
        self.assertTrue(self.trust.permits('provider','fixture','v2',3))
        self.assertFalse(self.trust.permits('provider','fixture','v1',3))
    def test_old_snapshot_epoch_rejected(self):
        old=self.trust.epoch();self.trust.revoke('provider','fixture','v1')
        self.assertFalse(self.trust.accepts_snapshot(old,self.trust.epoch()))
    def test_future_floor_denied(self):self.assertFalse(self.trust.permits('provider','fixture','v1',99))
    def test_unknown_key_denied(self):self.assertFalse(self.trust.permits('provider','fixture','other',0))
    def test_wrong_role_denied(self):self.assertFalse(self.trust.permits('verifier','fixture','v1',0))
    def test_concurrent_revoke_single_winner(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:
            results=list(p.map(lambda _:self.trust.revoke('provider','fixture','v1'),range(10)))
        self.assertEqual(results.count(True),1)
    def test_invalid_role(self):self.assertFalse(self.trust.add('unknown','fixture','v2'))
    def test_epoch_persists(self):
        epoch=self.trust.epoch();self.trust=DurableTrust(self.path)
        self.assertEqual(self.trust.epoch(),epoch)
    def test_revocation_increments_epoch(self):
        before=self.trust.epoch();self.trust.revoke('provider','fixture','v1')
        self.assertEqual(self.trust.epoch(),before+1)

if __name__=='__main__':unittest.main()
