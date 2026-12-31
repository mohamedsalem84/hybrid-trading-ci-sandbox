"""Synthetic third SQLite authority database. Not independently controlled custody."""
import sqlite3
from public_contract.phase_twenty_six_witness import witness_gate

class FixtureDurableAuthority:
    def __init__(self,path):
        self.path=path
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS floor (id INTEGER PRIMARY KEY CHECK(id=1), epoch INTEGER NOT NULL)')
            db.execute('INSERT OR IGNORE INTO floor(id,epoch) VALUES(1,0)')

    def read(self):
        try:
            with sqlite3.connect(self.path) as db:
                row=db.execute('SELECT epoch FROM floor WHERE id=1').fetchone()
                return row[0] if row and type(row[0]) is int and row[0]>=0 else None
        except sqlite3.DatabaseError:return None

    def advance(self,epoch,simulate_abort=False):
        if type(epoch) is not int or epoch<0:return False
        try:
            with sqlite3.connect(self.path,timeout=10,isolation_level=None) as db:
                db.execute('BEGIN IMMEDIATE')
                old=db.execute('SELECT epoch FROM floor WHERE id=1').fetchone()
                if not old or epoch<old[0]:db.execute('ROLLBACK');return False
                db.execute('UPDATE floor SET epoch=? WHERE id=1',(epoch,))
                if simulate_abort:db.execute('ROLLBACK');return False
                db.execute('COMMIT');return True
        except sqlite3.DatabaseError:return False


def durable_authority_gate(trust,witness,authority,role,identity,key_id):
    floor=authority.read()
    if floor is None or witness.read()!=floor or trust.epoch()!=floor:
        return False
    return witness_gate(trust,witness,role,identity,key_id)
