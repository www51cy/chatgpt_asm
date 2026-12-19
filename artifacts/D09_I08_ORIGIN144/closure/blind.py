"""Split fixtures before execution. All current-row answers stay in the verifier."""
import pathlib,sys,json,base64,hashlib,csv,gzip
from pathlib import Path
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[1])
u=here.parent/'unified'
s=(here/'history.py').read_text()
exec(s[:s.index("with gzip.open(u/'paired.csv.gz'")])
assert extended
def predict(clean,key):
    # Identity key selects the resident only. The decision takes no UID, tick or event label.
    x=dec(clean);B=2665;pc=get(x,B+218,4)
    ptr=get(x,B+222,7);reg=get(x,B+236,2)
    h=get(x,B+281,41);slot=(h>>1)&255
    child=mem(x,slot) if h and get(x,B+387*slot+32,2)==1 and get(x,B+387*slot,32)==h>>9 else None
    word=mem(x,0)[48+4*pc:52+4*pc];op=3*word[0]+word[1];arg=3*word[2]+word[3]
    a=R[key];a.current=(pc,word);a.order=a.order+1 if hasattr(a,'order') else 0
    p,v=a.before(op,arg,ptr,reg,child)
    test=setf(setf(x,222,7,p),236,2,v)
    y=run(test)
    grant=a.after(get(x,3,64),op,arg,pc,p,reg,child,word,get(y,B+236,2))
    return enc(test),enc(y),grant
chain=hashlib.sha256();keymap={};grants=[]
with gzip.open(u/'paired.csv.gz','rt') as f,open(tmp/'packets') as packets:
 for line,label in zip(packets,csv.DictReader(f),strict=True):
    i,t,uid,pre,post,cost,res=json.loads(line)
    assert int(label['row'])==i and all(hashlib.sha256(q.encode()).hexdigest()==label[k+'_sha'] for q,k in ((pre,'pre'),(post,'post')))
    raw=dec(pre);B=2665
    clean=enc(setf(setf(raw,222,7,get(raw,B+229,7)),236,2,get(raw,B+238,2)))
    key=keymap.setdefault(uid,object())
    test,y,grant=predict(clean,key)
    C['rows']+=1;C['different_from_clean']+=test!=clean
    C['pre_errors']+=test!=pre;C['post_errors']+=y!=post
    chain.update((test+' '+y+'\n').encode())
    if grant:
        receiver=int(label['child']);assert receiver>=0 and receiver not in keymap
        keymap[receiver]=object()
        R[keymap[receiver]].stride=grant[-1]
        grants.append([t,uid,receiver,*grant])
node.stdin.close();assert node.wait()==0 and C['rows']==53660
assert grants==json.loads((here/'roles.json').read_text())['grants']
print(json.dumps(dict(counts=C,pair_sha256=chain.hexdigest(),grants=grants),indent=2))
