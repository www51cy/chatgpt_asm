"""Single fixed original-start candidate; no rerun. Raw attempt/done + 92-cell rows."""
import csv,gzip,hashlib,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]; A=T.parent/'coexisting_branch_condition/run200'; O=T/'run229'
sys.path[:0]=[str(ROOT),str(ROOT/'engineering/interfaces'),str(ROOT/'bases/U1/G14J/source')]
from checkpoint import capture_checkpoint,restore_checkpoint,verify_checkpoint,_decode,_canonical_bytes,NODE_FIELDS
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool
from engineering.candidates.u1_content_route_coexistence import ContentRouteCoexistencePool,additional_route
from asm_core.state import unpack
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return json.loads(gzip.decompress(p.read_bytes()))
def enc(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
def rows(p):return [[getattr(n,k) for k in NODE_FIELDS] for n in sorted(p.nodes.values(),key=lambda n:n.uid)]
def new(cls,s):return cls(s['initial_state'],capacity=s['capacity'],budget=s['budget'],ttl=s['ttl'],input_tape=s['_input_tape'],input_law=s['input_law'],reference=s['reference'])
def exact(cp,cls):
    s=_decode(verify_checkpoint(cp)['pool_state']);p=new(cls,s);restore_checkpoint(p,cp);assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp;return p
def check(p,run_id):
    p.input_tape_sha256; a=capture_checkpoint(p,run_id=run_id);m,_=capture_node_tables(p,run_id=run_id,tick=p._next_tick,phase='post_tick' if p._next_tick else 'initial');u,x=memory_rows_to_matrix(m);assert u==tuple(r[0] for r in rows(p)) and x==tuple(tuple(r[3]) for r in rows(p));assert a==capture_checkpoint(p,run_id=run_id);exact(a,type(p));return a
def check_inputs():
    for line in (A/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1);p=A/name;b=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes());assert H(b)==h,name
    old=load(A/'start.json.gz');base=exact(old,CoexistingBranchPool);s=_decode(old['payload']['pool_state']);p=new(ContentRouteCoexistencePool,s);cp=check(p,'229-content-route-coexistence');s1=_decode(cp['payload']['pool_state']);assert s1.pop('content_route_events')==[] and s1==s and cp['payload']['nodes']==old['payload']['nodes'] and cp['payload']['rng_state']==old['payload']['rng_state'];
    e=load(A/'events.json.gz');j={x['tick']:x for x in e['joint_events'] if x['kind']=='expire'};prev={};hits=[]
    for line in gzip.open(A/'states.jsonl.gz','rt'):
        t,ns=json.loads(line);cur={x[0]:x for x in ns};x=j.get(t)
        if x:
            u=x['pair'][1];i,v=x['token'][1:];z=unpack(prev[u][3][:48]);hit=additional_route(z,s['_input_tape'][t],i,v)
            if hit is not None:
                out,newroute,terms,active,before=hit;hits.append(dict(tick=t,pair=x['pair'],token=x['token'],new_route=newroute,terms=terms,old_active=active,addresses=[14*i+6,42+i],before=[before[14*i+6],before[42+i]],after=[out[14*i+6],out[42+i]]))
        prev=cur
        if t>max(j):break
    assert len(hits)==8
    return p,cp,hits

def main():
    p,cp,hits=check_inputs();print(json.dumps(dict(start=cp['sha256'],opportunities=hits),ensure_ascii=False),flush=True)
    if len(sys.argv)>1 and sys.argv[1]=='preflight':return
    proto=json.loads((T/'PREREG229.json').read_text());assert proto['start_sha256']==cp['sha256'] and proto['runner_sha256']==H(Path(__file__).read_bytes()) and proto['candidate_sha256']==H((ROOT/'engineering/candidates/u1_content_route_coexistence.py').read_bytes()) and proto['budget']==p.budget==68488
    O.mkdir(exist_ok=False)
    def save(name,obj):
        (O/(name+'.gz')).write_bytes(gzip.compress(_canonical_bytes(obj),mtime=0))
    save('start.json',cp)
    olde=load(A/'events.json.gz');first=None;diff=0;peak=0;matched=0
    with gzip.GzipFile(filename=str(O/'states.jsonl.gz'),mode='wb',mtime=0) as st,gzip.GzipFile(filename=str(O/'attempts.jsonl.gz'),mode='wb',mtime=0) as at,gzip.open(A/'states.jsonl.gz','rt') as old:
        for t,line in enumerate(old):
            if t>=proto['budget']:raise AssertionError('over budget')
            bt,ref=json.loads(line);assert bt==t
            at.write(enc(['attempt',t])+b'\n');at.flush();p.step(t);now=rows(p);st.write(enc([t,now])+b'\n');at.write(enc(['done',t])+b'\n');peak=max(peak,len(now));assert peak<=3
            if now!=ref:
                diff+=1
                if first is None:first=t;print('first difference',t,flush=True)
            else:matched+=1
            if (t+1)%8192==0:
                ck=check(p,cp['payload']['run_id']);save(f'checkpoint{t+1}.json',ck);st.flush();at.flush();print(t+1,'births',sum(e[0]=='BIRTH' for e in p.events),'new routes',len(p.content_route_events),flush=True)
    assert p._next_tick==proto['budget']
    end=check(p,cp['payload']['run_id']);save('end.json',end);events={k:v for k,v in vars(p).items() if isinstance(v,list)};save('events.json',events)
    ob=[x for x in olde['events'] if x[0]=='BIRTH'];nb=json.loads(json.dumps([x for x in p.events if x[0]=='BIRTH']));res=dict(steps=p._next_tick,first_difference=first,different_ticks=diff,matching_ticks=matched,peak=peak,opportunities=hits,new_routes=p.content_route_events,control_births=[x[:5] for x in ob],candidate_births=[x[:5] for x in nb],exact_birth_matches=sum(x in ob for x in nb),end=end['sha256'],start=cp['sha256'],control_deliveries=sum(x['kind']=='advance' for x in olde['delivery_events']),candidate_deliveries=sum(x['kind']=='advance' for x in p.delivery_events),control_selfwrite_changes=sum(x['changed'] and x['ptr']>=48 for x in olde['selfwrites_all']),candidate_selfwrite_changes=sum(x['changed'] and x['ptr']>=48 for x in p.selfwrites_all));(O/'result.json').write_bytes(enc(res)+b'\n');
    with (O/'SHA256SUMS').open('w') as f:
        for q in sorted(O.iterdir()):
            if q.name=='SHA256SUMS':continue
            b=gzip.decompress(q.read_bytes()) if q.suffix=='.gz' else q.read_bytes();f.write(H(b)+'  '+(q.stem if q.suffix=='.gz' else q.name)+'\n')
    print(json.dumps(res,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
