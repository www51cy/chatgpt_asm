"""Design transaction model only. U is supplied by the authenticated unit-history adapter."""
import sqlite3, tempfile, hashlib, json
from pathlib import Path

def digest(b):return hashlib.sha256(b).digest()
def connect(path):
    db=sqlite3.connect(path)
    db.execute('pragma synchronous=EXTRA')
    return db

def register(db):
    # Fixed test run, required one shard per unit. Unit digest represents externally verified U.
    db.executescript("""
    CREATE TABLE policy(run TEXT PRIMARY KEY,spec TEXT NOT NULL);
    CREATE TABLE units(run TEXT,i INTEGER,h BLOB NOT NULL,terminal INTEGER,PRIMARY KEY(run,i));
    CREATE TABLE obs(run TEXT,i INTEGER,spec TEXT,part TEXT,unit BLOB NOT NULL,h BLOB NOT NULL,
                     PRIMARY KEY(run,i,spec,part)) WITHOUT ROWID;
    CREATE TABLE conflicts(run TEXT,i INTEGER,spec TEXT,part TEXT,unit BLOB,h BLOB,
                           PRIMARY KEY(run,i,spec,part,unit,h)) WITHOUT ROWID;
    INSERT INTO policy VALUES('r','required-v1');
    """)

def confirm(db,key,unit,body):
    run,i,spec,part=key
    with db:
        db.execute('BEGIN IMMEDIATE')
        if part!='all' or db.execute('SELECT h,spec FROM units JOIN policy USING(run) WHERE run=? AND i=?',(run,i)).fetchone()!=(unit,spec):
            return 'BAD_IDENTITY'
        h=digest(body)
        old=db.execute('SELECT h FROM obs WHERE run=? AND i=? AND spec=? AND part=?',key).fetchone()
        if old and old!=(h,):
            db.execute('INSERT OR IGNORE INTO conflicts VALUES(?,?,?,?,?,?)',(*key,unit,h))
            return 'CONFLICT'
        db.execute('INSERT OR IGNORE INTO obs VALUES(?,?,?,?,?,?)',(*key,unit,h))
        return h.hex()

def recover(db,D,objects):
    rows=db.execute("SELECT i,h,terminal FROM units WHERE run='r' ORDER BY i").fetchall()
    U=len(rows)
    if [x[0] for x in rows]!=list(range(1,U+1)) or D not in (U,U+1):return 'INVALID_PREFIX'
    if db.execute("SELECT 1 FROM conflicts WHERE run='r'").fetchone():return 'CONFLICT'
    terminal=bool(rows and rows[-1][2])
    for i,unit,_ in rows:
        key=('r',i,'required-v1','all')
        r=db.execute('SELECT unit,h FROM obs WHERE run=? AND i=? AND spec=? AND part=?',key).fetchone()
        if key not in objects or r!=(unit,digest(objects[key])):
            return 'TERMINATED_INCOMPLETE' if terminal else 'OBSERVATION_INCOMPLETE'
    if terminal:return 'TERMINATED' if D==U else 'INVALID_PREFIX'
    return 'READY' if D==U else 'PENDING_CONFIRM'

def test():
    report={}
    def check(label,value,expected):
        if value!=expected:raise ValueError((label,value,expected))
        report[label]=value
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'authority'
        db=connect(path);register(db)
        key=('r',1,'required-v1','all');u=digest(b'unit1');b=b'first'
        objects={key:b}
        check('tail',recover(db,1,objects),'PENDING_CONFIRM')
        with db:db.execute('INSERT INTO units VALUES(?,?,?,?)',('r',1,u,0))
        db.close();db=connect(path)
        check('restart_after_unit_only',recover(db,1,objects),'OBSERVATION_INCOMPLETE')
        check('wrong_unit',confirm(db,key,b'x',b),'BAD_IDENTITY')
        check('wrong_policy',confirm(db,('r',1,'other','all'),u,b),'BAD_IDENTITY')
        confirm(db,key,u,b) # response lost
        db.close();db=connect(path)
        check('retry',confirm(db,key,u,b),digest(b).hex())
        check('single',db.execute('SELECT count(*) FROM obs').fetchone()[0],1)
        check('ready',recover(db,1,objects),'READY')
        check('lost_body',recover(db,1,{}),'OBSERVATION_INCOMPLETE')
        check('changed_body',recover(db,1,{key:b'x'}),'OBSERVATION_INCOMPLETE')
        key2=('r',2,'required-v1','all');u2=digest(b'unit2')
        with db:db.execute('INSERT INTO units VALUES(?,?,?,?)',('r',2,u2,1))
        check('end_gap',recover(db,2,objects),'TERMINATED_INCOMPLETE')
        objects[key2]=b'last';confirm(db,key2,u2,objects[key2])
        check('prior_gap',recover(db,2,{key2:b'last'}),'TERMINATED_INCOMPLETE')
        check('end',recover(db,2,objects),'TERMINATED')
        check('duplicate_key',confirm(db,key,u,b'other'),'CONFLICT')
        db.close();db=connect(path)
        check('conflict_restart',recover(db,2,objects),'CONFLICT')
        check('preserved',db.execute('SELECT h FROM obs WHERE i=1').fetchone()[0].hex(),digest(b).hex())
        db.close()
    return report
if __name__=='__main__':print(json.dumps(test(),indent=2))
