"""A. Compare SQLite recovery to a separate finite prefix oracle."""
import itertools,json,sqlite3
from verify_d05_observation import register,confirm,recover,digest
if not __debug__:raise RuntimeError('assertions required')
counts={}
for n in range(4):
    for states in itertools.product(('missing','lost','changed','valid','conflict'),repeat=n):
        for end in range(1+(n>0)):
            db=sqlite3.connect(':memory:')
            register(db)
            objects={}
            for i,state in enumerate(states,1):
                unit=digest(bytes([i]));key=('r',i,'required-v1','all')
                with db:db.execute('INSERT INTO units VALUES(?,?,?,?)',('r',i,unit,int(end and i==n)))
                if state=='missing':continue
                confirm(db,key,unit,b'a')
                if state!='lost':objects[key]=b'x' if state=='changed' else b'a'
                if state=='conflict':confirm(db,key,unit,b'b')
            for tail in range(2-end):
                if 'conflict' in states:want='CONFLICT'
                elif any(x!='valid' for x in states):want='TERMINATED_INCOMPLETE' if end else 'OBSERVATION_INCOMPLETE'
                elif end:want='TERMINATED'
                else:want='PENDING_CONFIRM' if tail else 'READY'
                assert recover(db,n+tail,objects)==want
                counts[want]=counts.get(want,0)+1
            db.close()
print(json.dumps(dict(revision='a5f23f3dd01f05009022ed5cdaafa5a9fd8309e3',cases=sum(counts.values()),states=counts),indent=2))
