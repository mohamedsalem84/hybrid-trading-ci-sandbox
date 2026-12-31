"""Synthetic crash points between three fixture stores; no trading or real authority."""
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHILD = '''import os,sqlite3,sys
root,point=sys.argv[1:]; db=os.path.join(root,'trust.db')
if point=='before_trust':os._exit(61)
with sqlite3.connect(db) as c:c.execute('UPDATE trust SET epoch=2')
if point=='after_trust':os._exit(62)
with open(os.path.join(root,'witness.txt'),'w') as f:f.write('2')
if point=='after_witness':os._exit(63)
with open(os.path.join(root,'authority.txt'),'w') as f:f.write('2')
os._exit(64)
'''

def inspect(root):
    """Read only, fail closed for missing, corrupt, mismatched or stale trust."""
    try:
        with sqlite3.connect(root/'trust.db') as c:
            if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':return False
            epoch=c.execute('SELECT epoch FROM trust').fetchone()[0]
        witness=int((root/'witness.txt').read_text())
        authority=int((root/'authority.txt').read_text())
        return isinstance(epoch,int) and epoch>=2 and epoch==witness==authority
    except (OSError,ValueError,TypeError,sqlite3.Error,IndexError):return False

class Phase31(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        with sqlite3.connect(self.root/'trust.db') as c:
            c.execute('CREATE TABLE trust(epoch INTEGER NOT NULL)');c.execute('INSERT INTO trust VALUES(1)')
        (self.root/'witness.txt').write_text('1');(self.root/'authority.txt').write_text('1')
    def tearDown(self):self.tmp.cleanup()
    def crash(self,point,code):
        p=subprocess.run([sys.executable,'-c',CHILD,str(self.root),point],capture_output=True,text=True,timeout=10)
        self.assertEqual(p.returncode,code,p.stderr)
    def test_before_trust_stale_state_denied(self):
        self.crash('before_trust',61);self.assertFalse(inspect(self.root))
    def test_after_trust_partial_denied(self):
        self.crash('after_trust',62);self.assertFalse(inspect(self.root))
    def test_after_witness_partial_denied(self):
        self.crash('after_witness',63);self.assertFalse(inspect(self.root))
    def test_all_updated_consistent(self):
        self.crash('after_authority',64);self.assertTrue(inspect(self.root))
    def test_old_authority_cannot_be_reinstated(self):
        self.crash('after_authority',64);(self.root/'authority.txt').write_text('1');self.assertFalse(inspect(self.root))
    def test_old_witness_cannot_be_reinstated(self):
        self.crash('after_authority',64);(self.root/'witness.txt').write_text('1');self.assertFalse(inspect(self.root))
    def test_missing_store_denied(self):
        self.crash('after_authority',64);(self.root/'authority.txt').unlink();self.assertFalse(inspect(self.root))
    def test_no_repair_of_partial_state(self):
        self.crash('after_trust',62)
        before=((self.root/'witness.txt').read_bytes(),(self.root/'authority.txt').read_bytes())
        self.assertFalse(inspect(self.root))
        self.assertEqual(before,((self.root/'witness.txt').read_bytes(),(self.root/'authority.txt').read_bytes()))

if __name__=='__main__':unittest.main()
