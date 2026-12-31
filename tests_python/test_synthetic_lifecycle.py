import os
import tempfile
import threading
import unittest
from public_contract.synthetic_lifecycle import connect, fixture_seed, claim, halt, Denied


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp.name, 'state.sqlite')
        self.db = connect(self.path)
        fixture_seed(self.db, 't1', 'o1', 'q1', 1)
        self.args = ('t1', 'o1', 'q1', 1)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def resume_fixture_only(self):
        # Explicitly a synthetic test setup, never exposed to an operator or broker.
        self.db.execute('UPDATE state SET halted=0 WHERE id=1')

    def test_default_halt_denies(self):
        with self.assertRaisesRegex(Denied, 'HALTED'):
            claim(self.db, *self.args)

    def test_single_use_and_restart(self):
        self.resume_fixture_only()
        self.assertTrue(claim(self.db, *self.args))
        self.db.close()
        self.db = connect(self.path)
        with self.assertRaisesRegex(Denied, 'INVALID_OR_REPLAYED'):
            claim(self.db, *self.args)

    def test_binding_mismatch_denied(self):
        self.resume_fixture_only()
        for index, value in enumerate(('wrong-token', 'wrong-order', 'wrong-evidence', 2)):
            args = list(self.args)
            args[index] = value
            with self.subTest(index=index), self.assertRaises(Denied):
                claim(self.db, *args)
        self.assertEqual(self.db.execute('SELECT consumed FROM approvals').fetchone(), (0,))

    def test_crash_rolls_back(self):
        self.resume_fixture_only()
        with self.assertRaisesRegex(RuntimeError, 'SIMULATED_CRASH'):
            claim(self.db, *self.args, simulate_crash=True)
        self.assertEqual(self.db.execute('SELECT consumed FROM approvals').fetchone(), (0,))
        self.assertTrue(claim(self.db, *self.args))

    def test_halt_blocks_unused_approval(self):
        self.resume_fixture_only()
        halt(self.db)
        with self.assertRaisesRegex(Denied, 'HALTED'):
            claim(self.db, *self.args)

    def test_concurrent_claim_exactly_one(self):
        self.resume_fixture_only()
        results = []
        barrier = threading.Barrier(2)
        lock = threading.Lock()
        def worker():
            db = connect(self.path)
            try:
                barrier.wait(timeout=5)
                try:
                    claim(db, *self.args)
                    result = 'accepted'
                except Denied:
                    result = 'denied'
                with lock:
                    results.append(result)
            finally:
                db.close()
        threads = [threading.Thread(target=worker) for _ in range(2)]
        for t in threads: t.start()
        for t in threads: t.join(timeout=10)
        self.assertTrue(all(not t.is_alive() for t in threads))
        self.assertCountEqual(results, ['accepted', 'denied'])


if __name__ == '__main__':
    unittest.main()
