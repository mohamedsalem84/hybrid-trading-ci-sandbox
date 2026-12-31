"""Synthetic SQLite trust registry with monotonic version floor. Not production custody."""
import sqlite3

SCHEMA = '''CREATE TABLE IF NOT EXISTS keys (role TEXT NOT NULL, identity TEXT NOT NULL, key_id TEXT NOT NULL, state TEXT NOT NULL, PRIMARY KEY(role, identity, key_id));
CREATE TABLE IF NOT EXISTS trust_meta (id INTEGER PRIMARY KEY CHECK(id=1), epoch INTEGER NOT NULL);
INSERT OR IGNORE INTO trust_meta(id,epoch) VALUES(1,0);'''

class DurableTrust:
    def __init__(self,path):
        self.path=path
        with sqlite3.connect(path) as db:db.executescript(SCHEMA)

    def _change(self,role,identity,key_id,operation):
        if role not in ('provider','verifier') or not all(isinstance(x,str) and x for x in (identity,key_id)):
            return False
        with sqlite3.connect(self.path,timeout=10,isolation_level=None) as db:
            try:
                db.execute('BEGIN IMMEDIATE')
                if operation=='add':
                    db.execute('INSERT INTO keys(role,identity,key_id,state) VALUES(?,?,?,?)',(role,identity,key_id,'active'))
                else:
                    cur=db.execute("UPDATE keys SET state='revoked' WHERE role=? AND identity=? AND key_id=? AND state='active'",(role,identity,key_id))
                    if cur.rowcount!=1:
                        db.execute('ROLLBACK');return False
                db.execute('UPDATE trust_meta SET epoch=epoch+1 WHERE id=1')
                db.execute('COMMIT');return True
            except sqlite3.IntegrityError:
                db.execute('ROLLBACK');return False

    def add(self,role,identity,key_id):return self._change(role,identity,key_id,'add')
    def revoke(self,role,identity,key_id):return self._change(role,identity,key_id,'revoke')

    def epoch(self):
        with sqlite3.connect(self.path) as db:return db.execute('SELECT epoch FROM trust_meta WHERE id=1').fetchone()[0]

    def permits(self,role,identity,key_id,minimum_epoch):
        if role not in ('provider','verifier') or not isinstance(minimum_epoch,int) or isinstance(minimum_epoch,bool):return False
        with sqlite3.connect(self.path) as db:
            epoch=db.execute('SELECT epoch FROM trust_meta WHERE id=1').fetchone()[0]
            row=db.execute('SELECT state FROM keys WHERE role=? AND identity=? AND key_id=?',(role,identity,key_id)).fetchone()
            return epoch>=minimum_epoch and row is not None and row[0]=='active'

    def accepts_snapshot(self,snapshot_epoch,minimum_epoch):
        """Reject an explicitly supplied stale snapshot. Cannot detect full DB rollback without an external anchor."""
        return isinstance(snapshot_epoch,int) and not isinstance(snapshot_epoch,bool) and isinstance(minimum_epoch,int) and not isinstance(minimum_epoch,bool) and snapshot_epoch>=minimum_epoch and snapshot_epoch==self.epoch()
