"""Fail-closed opening of existing synthetic authority state. No trading."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

class ExistingAuthority:
    def __init__(self,path,expected_floor):
        self.path=Path(path);self.expected_floor=expected_floor
    def inspect(self):
        if not self.path.is_file() or type(self.expected_floor) is not int or self.expected_floor<1:return False
        try:
            with sqlite3.connect('file:'+str(self.path)+'?mode=ro',uri=True) as c:
                if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':return False
                row=c.execute('SELECT epoch FROM state').fetchone()
                if not row or type(row[0]) is not int:return False
                return row[0]>=self.expected_floor
        except (sqlite3.Error,OSError,TypeError,ValueError):return False

class Phase36(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'authority.db'
        with sqlite3.connect(self.path) as c:
            c.execute('CREATE TABLE state(epoch INTEGER NOT NULL)');c.execute('INSERT INTO state VALUES(4)')
    def tearDown(self):self.tmp.cleanup()
    def check(self,floor=4):return ExistingAuthority(self.path,floor).inspect()
    def test_existing_valid(self):self.assertTrue(self.check())
    def test_missing_db_denied(self):
        self.path.unlink();self.assertFalse(self.check());self.assertFalse(self.path.exists())
    def test_reset_db_denied_by_external_expected_floor(self):
        with sqlite3.connect(self.path) as c:c.execute('UPDATE state SET epoch=1')
        self.assertFalse(self.check())
    def test_missing_schema_denied(self):
        with sqlite3.connect(self.path) as c:c.execute('DROP TABLE state')
        self.assertFalse(self.check())
    def test_invalid_floor_denied(self):self.assertFalse(self.check(0))
    def test_unavailable_floor_denied(self):self.assertFalse(ExistingAuthority(self.path,None).inspect())
    def test_future_floor_denied(self):self.assertFalse(self.check(5))
    def test_corrupt_database_denied(self):
        self.path.write_bytes(b'not sqlite');self.assertFalse(self.check())
    def test_read_only_no_repair(self):
        before=self.path.read_bytes();self.assertTrue(self.check());self.assertEqual(before,self.path.read_bytes())
    def test_after_restart_missing_denied(self):
        self.path.unlink();self.assertFalse(ExistingAuthority(self.path,4).inspect())
    def test_no_approval_surface(self):self.assertFalse(hasattr(ExistingAuthority(self.path,4),'issue_trusted_approval'))

if __name__=='__main__':unittest.main()
