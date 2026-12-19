"""Design-only phase deltas: reuse U1 JSON operations, not its completed-tick schema."""
import base64, csv, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'engineering'/'interfaces'))
from incremental_checkpoint import _diff, apply_delta, canonical_json
from streaming import CsvStreamWriter

def sha(b):
    return hashlib.sha256(b).hexdigest()

def binary(x):
    return base64.b64decode(x['state'],validate=True)

def words(x):
    b = binary(x)
    return {'word':[b[i:i+8].hex() for i in range(0,len(b),8)]}

def packet(identity,state):
    data = bytes.fromhex(''.join(state['word']))
    return json.dumps(dict(identity=identity,state=base64.b64encode(data).decode()),separators=(',',':')).encode()

def main():
    packets = json.loads(subprocess.check_output(['node',str(HERE/'verify_d04_resume.js'),'--delta']))
    assert len(packets)==69
    header = packets[0]['identity']
    assert all(x['identity']==header for x in packets)
    digest = [sha(json.dumps(x,separators=(',',':')).encode()) for x in packets]
    fields=('from_unit','to_unit','ordinal','op','path','before_json','after_json')
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'changes.csv'
        with CsvStreamWriter(path,fields) as out:
            for i,(a,b) in enumerate(zip(packets,packets[1:])):
                for k,(op,p,u,v) in enumerate(_diff(words(a),words(b))):
                    assert op=='replace'
                    out.write(dict(from_unit=i,to_unit=i+1,ordinal=k,op=op,path=p,
                                   before_json=canonical_json(u),after_json=canonical_json(v)))
        rows=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
        def replay(changes):
            state=words(packets[0]);cursor=0
            for i in range(68):
                k=0
                while cursor<len(changes) and int(changes[cursor]['from_unit'])==i:
                    r=changes[cursor];assert int(r['to_unit'])==i+1 and int(r['ordinal'])==k
                    state=apply_delta(state,r);k+=1;cursor+=1
                assert k and sha(packet(header,state))==digest[i+1]
            assert cursor==len(changes)
        replay(rows)
        for wrong in [rows[1:],rows[::-1],rows+[rows[-1]],[dict(rows[0],before_json='"ffff"')]+rows[1:]]:
            try:
                replay(wrong)
            except (AssertionError,ValueError):
                pass
            else:
                raise AssertionError('bad delta accepted')
        evidence={'first':packets[0],'input21':[0,0x4e2d,0x110000,0x10ffff,0xd800],
                  'observer':'observer:0\n','packetSHA256':digest,'deltaSHA256':sha(path.read_bytes())}
        data=(json.dumps(evidence,indent=2)+'\n').encode()
        for name,content in [('D04_RESUME_DELTA.csv',path.read_bytes()),('D04_RESUME_FIXTURE.json',data)]:
            if '--emit' in sys.argv:
                (HERE/name).write_bytes(content)
            else:
                assert (HERE/name).read_bytes()==content
        print(json.dumps(dict(packets=len(packets),unitTransitions=68,wordChanges=len(rows),
                              rawBytes=sum(map(lambda x:len(binary(x)),packets)),csvBytes=path.stat().st_size,
                              rejected=4,sha256=sha(data)),indent=2))
if __name__=='__main__':
    main()
