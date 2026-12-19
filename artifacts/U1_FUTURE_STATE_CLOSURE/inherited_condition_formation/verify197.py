"""Zero-step evidence verifier; independent of run197's result summaries."""
import csv, gzip, hashlib, json, os
from pathlib import Path
from itertools import chain
import run181 as r
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as Base
from asm_core._bootstrap.isa import decode_code
ROOT=Path(os.environ['ASM_ROOT']); RAW=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/environment_certificate_causal/run191'; PREV=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/inherited_writer_condition/run196'; P=Path(__file__).parent; OUT=P/'run197'

def check_manifest(path):
    n=0
    for line in (path/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split(None,1); f=path/name
        data=f.read_bytes() if f.exists() else gzip.decompress((path/(name+'.gz')).read_bytes()); assert hashlib.sha256(data).hexdigest()==digest,name;n+=1
    return n

def main():
    hashes={str(p.name):check_manifest(p) for p in (RAW,PREV,OUT)}
    s=r.load(PREV/'status.json')['spec']; a=r.load(RAW/'events.json.gz');b=r.load(OUT/'events.json.gz'); old,new=[[e for e in x['events'] if e[0]=='BIRTH'] for x in (a,b)]
    assert len(old)==14 and len(new)==15 and old[:13]==new[:13] and old[13][:5]==new[13][:5]
    assert new[14][:5]==['BIRTH',67089,14,15,14]
    common=r.load(OUT/'common.json.gz');end=r.load(OUT/'end.json.gz');p=r.exact(common,r._decode(r.verify_checkpoint(common)['pool_state']),Base);q=r.exact(end,r._decode(r.verify_checkpoint(end)['pool_state']),Base);assert p._next_tick==s['condition_created'] and q._next_tick==68488
    assert all(json.loads(r.enc(getattr(q,k)))==v for k,v in b.items())
    assert p.nodes[s['pair'][0]].mem[s['address']]==s['value'] and tuple(s['pair']) not in p.production_contracts
    ca,cb=[[x for x in e['production_role_events'] if x['kind']=='contract' and x['pair']==s['pair']] for e in (a,b)];assert len(ca)==len(cb)==1;assert ca[0]['tick']==cb[0]['tick']==s['condition_created'];assert {**ca[0],'cells':[x for x in ca[0]['cells'] if x[0]!=s['address']]}==cb[0]
    prev=None;diffs=0;first=None;matrix=[];last=None;count=0
    with gzip.open(RAW/'seg00/states.jsonl.gz','rt') as f0,gzip.open(RAW/'seg01/states.jsonl.gz','rt') as f1,gzip.open(OUT/'states.jsonl.gz','rt') as f2,gzip.open(OUT/'attempts.jsonl.gz','rt') as log:
        for line in chain(f0,f1):
            t,x=json.loads(line);u,y=json.loads(next(f2));assert t==u==57344+count;count+=1
            assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
            if t==s['condition_created']:assert prev==r.row(p)
            if x!=y:
                diffs+=1
                if first is None:first=t
            if t in (s['condition_created'],65102,65719,67089,68487):
                ax={z[0]:z[3] for z in x};by={z[0]:z[3] for z in y}
                for uid in sorted(ax.keys()|by.keys()):
                    for i in range(92):matrix.append([t,uid,i,'content' if i<48 else 'program',ax.get(uid,[None]*92)[i],by.get(uid,[None]*92)[i],uid in ax,uid in by])
            prev=y;last=y
        assert not f2.read() and not log.read()
    assert count==11144 and first==65102 and diffs==3386 and last==r.row(q)
    write=[]
    for arm,e in [('control',a),('formation_withdrawal',b)]:
        hit=[x for x in e['trace'] if x['tick']==65102 and x['uid']==13 and x['op']==2 and x['child']==14];assert len(hit)==1;write.append(hit[0]);
    assert [x['ptr'] for x in write]==[69,41] and all(x['reg']==2 for x in write)
    first14=[]
    for e in (a,b):
        hit=[x for x in e['trace'] if x['uid']==14 and x['pc']==5];assert hit;first14.append(hit[0]);
    assert [(x['tick'],x['op']) for x in first14]==[(65723,2),(65723,0)]
    rule=new[14][5][:4];assert decode_code(rule)==(5,8)
    links=[]
    for addr,val in enumerate(rule,48):
        hit=[x for x in b['trace'] if x['uid']==14 and x['child']==15 and x['op']==2 and x['arg']==0 and x['ptr']==addr and x['tick']<=67089];assert hit and hit[-1]['reg']==val;links.append(hit[-1])
    ex15=[x for x in b['trace'] if x['uid']==15];assert len(ex15)==13 and all(x['op']==5 and x['arg']==8 and x['pc']==0 for x in ex15) and ex15[0]['tick']==67090
    assert not [x for x in b['events'] if x[0]=='ALLOC' and x[2]==15]
    grants=[x for x in b['delivery_events'] if x['kind']=='grant' and x['uid']==15];assert len(grants)==1 and grants[0]['stride']==91
    def advances(e,pair):return [x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair]
    assert [len(advances(e,[13,14])) for e in (a,b)]==[92,92]
    assert [len(advances(e,[14,15])) for e in (a,b)]==[2,91] and len({x['address'] for x in advances(b,[14,15])})==91
    assert not advances(b,[15,16])
    with (P/'matrix197.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','uid','address','band','control','withdrawal','control_present','withdrawal_present']);w.writerows(matrix)
    data={'hashes':hashes,'ticks':count,'first_node_difference':first,'different_node_ticks':diffs,'full_births_unchanged':13,'birth_identity_unchanged':14,'control_births':14,'withdrawal_births':15,'first_write_difference':write,'first_pc5':first14,'uid15_birth':new[14],'uid15_initial_word_writes':links,'uid15_first_execution':ex15[0],'uid15_halt_executions':len(ex15),'uid15_grant':grants[0],'uid15_allocations':0,'uid15_advances':0,'control_pair13_14_advances':92,'withdrawal_pair13_14_advances':92,'control_pair14_15_advances':2,'withdrawal_pair14_15_advances':91,'matrix_rows':len(matrix),'common_sha256':common['sha256'],'end_sha256':end['sha256']}
    r.write(P/'verified197.json',data);print(r.enc(data))
if __name__=='__main__':main()
