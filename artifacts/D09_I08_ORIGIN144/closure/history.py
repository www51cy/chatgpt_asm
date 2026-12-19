"""Bounded per-resident hypothesis. Identity is used only to align a resident across permuted fixtures."""
from pathlib import Path
import base64,math,sys,gzip,csv,json,collections,io,hashlib,subprocess
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[1])
u=here.parent/'unified'
class Resident:
    def __init__(self):
        self.stride=None;self.source=None;self.reset()
    def reset(self):
        self.cursor=None;self.valid=False;self.writer=None;self.builder={}
    def before(self,op,arg,ptr,reg,child):
        if child is None:return ptr,reg
        if op==7 and self.valid and 3 in child and child[ptr]!=3:
            return ptr,(reg-child[ptr])%3
        if not (op==2 and arg%2==0 and self.stride and self.source and self.source[0]==6 and self.source[2]==reg):return ptr,reg
        addr=ptr if self.cursor is None else self.cursor
        if self.writer:
            k,word=self.writer
            for i,v in enumerate(word,k):
                if child[i]==3 and v==reg:return i,reg
            for target in (3,reg,None):
                for j in range(92):
                    i=(addr+j*self.stride)%92
                    if not k<=i<k+4 and (target is None or child[i]==target):return i,reg
        return addr,reg
    def after(self,t,op,arg,pc,ptr,reg,child,word,value):
        if op in (1,6):
            self.source=op,arg if op==6 and arg!=8 else ptr,value
        if child is None:return
        if op==4 and 3 not in child:
            grant=max(self.builder.values(),default=None)
            self.reset()
            return grant
        if op!=2 or arg%2:return
        src=self.source if self.source and self.source[2]==reg else None
        if src and src[0]==1 and src[1]==ptr and ptr>=48:self.valid=True
        if ptr>=48:
            self.builder.pop(ptr,None)
            if src:
                d=(ptr-src[1])%92
                if math.gcd(92,d)==1:self.builder[ptr]=(t,ptr,src[1],d)
        if self.stride and src:
            if src[0]==6:self.cursor=(ptr+self.stride)%92
            k=48+4*pc
            if not self.writer and all((reg if i==ptr else child[i]) in (3,v) for i,v in enumerate(word,k)):
                self.writer=(k,word)
def get(x,p,w):return (x>>p)&((1<<w)-1)
def mem(x,i):return [get(x,2665+387*i+34+k*2,2) for k in range(92)]
def setf(x,k,w,v):
    p=2665+k
    return (x&~(((1<<w)-1)<<p))|(v<<p)
def enc(x):return base64.b64encode(x.to_bytes(479,'little')).decode()
def dec(s):return int.from_bytes(base64.b64decode(s),'little')
node=subprocess.Popen(['node',str(u/'regress.js')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def run(x):
    print(json.dumps({'pre':enc(x)}),file=node.stdin,flush=True)
    return dec(json.loads(node.stdout.readline())['post'])
extended="--roles" in sys.argv
if extended:
    from roles import witnessed
    Resident=witnessed(Resident)
prefix="roles" if extended else "history"
R=collections.defaultdict(Resident);C=collections.Counter();grants=[]
out=io.StringIO();write=csv.writer(out,lineterminator='\n').writerow
write('row tick uid op stored_ptr predicted_ptr observed_ptr native_reg predicted_reg observed_reg expected_pc actual_pc material_match fill_hit'.split())
with gzip.open(u/'paired.csv.gz','rt') as f,open(tmp/'packets') as packets:
 for line,label in zip(packets,csv.DictReader(f),strict=True):
    i,t,uid,pre,post,cost,res=json.loads(line)
    assert int(label['row'])==i and all(hashlib.sha256(q.encode()).hexdigest()==label[k+'_sha'] for q,k in ((pre,'pre'),(post,'post')))
    raw=dec(pre);actual=dec(post);B=2665
    pc=get(raw,B+218,4);ptr=get(raw,B+229,7);reg=get(raw,B+238,2)
    x=setf(setf(raw,222,7,ptr),236,2,reg)
    h=get(x,B+281,41);slot=(h>>1)&255
    child=mem(x,slot) if h and get(x,B+387*slot+32,2)==1 and get(x,B+387*slot,32)==h>>9 else None
    word=mem(x,0)[48+4*pc:52+4*pc];op=3*word[0]+word[1];arg=3*word[2]+word[3]
    state=R[uid]
    state.current=(pc,word);state.order=i
    p,v=state.before(op,arg,ptr,reg,child)
    test=setf(setf(x,222,7,p),236,2,v)
    y=run(test) if op in (2,7) else actual
    if op not in (2,7):assert test==raw
    grant=state.after(t,op,arg,pc,p,reg,child,word,get(y,B+236,2))
    if grant:
        # Only the receiver's identity is used, never as a policy input.
        receiver=int(label['child']);assert receiver>=0 and receiver not in R
        R[receiver].stride=grant[-1];grants.append([t,uid,receiver,*grant])
    C['rows']+=1
    if op not in (2,7):continue
    p0=get(raw,B+222,7);r0=get(raw,B+236,2)
    m=all(mem(y,j)==mem(actual,j) for j in range(3))
    exp=get(actual,B+218,4);got=get(y,B+218,4);fill=-1
    if op==7:
        C['branches']+=1;C['branch_errors']+=got!=exp
        if 'relation_dual' in label['tags']:C['relation_pc_hit']+=got==exp
        else:C['new_branch_errors']+=got!=exp
    if op==2:
        C['write_attempts']+=1;C['material_errors']+=not m
        C['address_errors']+=p!=p0
        if ptr!=p0:C['temporary_match']+=p==p0
        else:C['native_address_errors']+=p!=p0
        if 'fill' in label['tags'].split(';'):
            assert child is not None and child[p0]==3
            fill=int(mem(y,slot)[p0]==mem(actual,slot)[p0]!=3)
            C['fill_hit']+=fill;C['fills']+=1
            C['lost_recovered']+=int(ptr!=p0)*fill
            C['new_fill_losses']+=int(ptr==p0)*(1-fill)
    write([i,t,uid,op,ptr,p,p0,reg,v,r0,exp,got,int(m),fill])
node.stdin.close();assert node.wait()==0 and C['rows']==53660 and C['fills']==1290
(tmp/(prefix+'.csv.gz')).write_bytes(gzip.compress(out.getvalue().encode(),mtime=0))
(tmp/(prefix+'.json')).write_text(json.dumps(dict(counts=C,grants=grants),indent=2)+'\n')
print(C,grants)
