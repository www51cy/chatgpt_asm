"""Verify saved synthetic host fixtures. No ASM imports or computation."""
import json,hashlib,sqlite3,sys,gzip,tempfile
from pathlib import Path

def verify(root):
    raw=root/'raw'; members={}
    for line in (root/'RAW_SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1);b=gzip.decompress((raw/(name+'.gz')).read_bytes());assert hashlib.sha256(b).hexdigest()==digest;members[name]=b
    result={}
    for n,target in [('direct10',10),('direct30',30),('direct60',60)]:
        rows=[json.loads(x) for x in members[n+'/heartbeat.jsonl'].splitlines()];steps=[x for x in rows if x['kind']=='step'];h=b'host-fixture-v1';expected=[]
        for i,x in enumerate(steps,1):
            for _ in range(10000):h=hashlib.sha256(h).digest()
            assert x['i']==i and x['digest']==h.hex();expected.append((i,h.hex()))
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'fixture.db';f.write_bytes(members[n+'/fixture.db']);con=sqlite3.connect(f.resolve().as_uri()+'?mode=ro',uri=True);actual=con.execute('select * from checks order by i').fetchall();integrity=con.execute('pragma integrity_check').fetchone()[0];con.close();assert actual==expected and integrity=='ok'
        complete=rows[-1]['kind']=='complete';assert complete==(n!='direct60');assert len(steps)==(target if complete else 34)
        if complete:assert json.loads(members[n+'/result.json'])==rows[-1]
        result[n]={'requested_s':target,'completed':complete,'steps':len(steps),'db_rows':len(actual),'last_elapsed_s':rows[-1]['elapsed_s'],'integrity':integrity,'digest':h.hex()}
    rows=[json.loads(x) for x in members['idle40/heartbeat.jsonl'].splitlines()];assert [x['i'] for x in rows]==list(range(34));result['idle40']={'requested_s':40,'completed':False,'rows':len(rows),'last_elapsed_s':rows[-1]['elapsed_s']}
    result['verified_raw_files']=len(members);return result
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True,indent=2))
