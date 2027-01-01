"""Zero-transition preparation of a new blank origin using exact §200 tape."""
import gzip,hashlib,json,sys
from pathlib import Path
import relative_kernel as k
ROOT=Path(__file__).resolve().parent
SOURCE_BLOB='0588713d0a26f32de4313624f95458210c47bc65'
SOURCE_RAW='2217a3da925423611dc9df9fe2ed669fd6110df98d3159201b038272def3fc80'
SOURCE_PAYLOAD='9d5daa3c2f5b7b35d9ecc902752c61c528e8186fd6de045e77dd4e78d70bac59'
TAPE='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
CANDIDATE='6397adf2654f01716e3ad2f84b9042628f67af4e418ad2d602d5c099bca9fceb'
BLANK='247d2a638a011a0d623aa7264a0dfb66d96c3f288e60f16583b43165b83a2e5d'
def sha(b):return hashlib.sha256(b).hexdigest()
def prepare(path):
    gz=Path(path).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(gz)).encode()+b'\0'+gz).hexdigest()==SOURCE_BLOB
    raw=gzip.decompress(gz);assert sha(raw)==SOURCE_RAW
    x=json.loads(raw);p=x['payload']
    assert sha(json.dumps(p,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())==x['sha256']==SOURCE_PAYLOAD
    s=dict(p['pool_state']['items']);n=dict(p['nodes'][0]['items']);t=s['_input_tape'];m=n['mem']['items']
    assert p['next_tick']==0 and len(p['nodes'])==1 and s['capacity']==3 and s['ttl']==40000 and s['budget']==68488
    assert s['input_law']=='widened' and len(t)==68488 and sha(t.encode())==p['input_tape_sha256']==TAPE
    assert all(not 0xd800<=ord(c)<=0xdfff for c in t) and len(m)==92 and all(v==0 for v in m[48:])
    assert sha((ROOT/'relative_kernel.py').read_bytes())==CANDIDATE
    c=k.Config();b=k.Body(k.LIVE,1,0,None,(0,)*c.n);state=k.State(0,0,(b,k.empty(c),k.empty(c)))
    cp=k.checkpoint(c,state);assert sha(cp.encode())==BLANK and k.restore(cp)==(c,state)
    mapping=k.State(0,0,(k.Body(k.LIVE,1,0,None,tuple(m)+(0,)*(c.n-len(m))),k.empty(c),k.empty(c)))
    a,_,_=k.relations(c,mapping.bodies);z,_,_=k.relations(c,state.bodies)
    assert len(z)==8 and all(q['kind']=='WRITE' and q['target']==q['value']==0 for q in z)
    assert [(q['kind'],q['target']) for q in a if q['kind']!='WRITE']==[('ALLOC',2)]
    result=dict(status='ZERO_TRANSITION_ORIGIN_PREPARED_NOT_AUTHORIZED',source_blob=SOURCE_BLOB,source_logical_sha256=SOURCE_RAW,
        source_payload_sha256=SOURCE_PAYLOAD,tape_chars=len(t),tape_sha256=TAPE,candidate_sha256=CANDIDATE,
        original_mapping_sha256=sha(k.checkpoint(c,mapping).encode()),original_mapping_static_lifecycle=[q for q in a if q['kind']!='WRITE'],
        proposed_blank_checkpoint_sha256=BLANK,proposed_blank_static_offers=z,config=vars(c),budget=len(t),native_calls=0,natural_calls=0)
    return c,state,tuple(map(ord,t)),result
if __name__=='__main__':
    _,_,_,r=prepare(sys.argv[1])
    print(json.dumps(r,indent=2,sort_keys=True))
