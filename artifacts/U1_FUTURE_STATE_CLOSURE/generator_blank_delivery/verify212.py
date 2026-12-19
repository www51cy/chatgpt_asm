"""Zero new machine ticks: verify every new segment, archived control, actual
WRITE routes, complete checkpoint restoration and matrix non-interference."""
import collections as co,csv,gzip,json,sys
from pathlib import Path
from run212 import T,F,R,A,V,Q,O,BOUNDS,B,C,exact,row,H,load,preflight,load_end
from checkpoint import capture_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from production_projection import normalized
from asm_core._bootstrap.isa import decode_code

def clean(x):return json.loads(json.dumps(x))
def write(path,rows,keys=None):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys or list(rows[0]));w.writeheader();w.writerows(rows)
def state_rows(d):
    with gzip.open(d/'states.jsonl.gz','rt') as f:
        for l in f:yield json.loads(l)
def lookup(rows,u):return next((r for r in rows if r[0]==u),None)
def memword(r,pc):return ''.join(map(str,r[3][48+4*pc:52+4*pc])) if r else ''
def fill(r):return sum(v is not None for v in r[3]) if r else 0

def verify(out):
    out=Path(out);out.mkdir(exist_ok=False)
    spec=json.loads((T/'PREREG212.json').read_text());assert H((T/'run212.py').read_bytes())==spec['runner_sha256'];assert H((R/'engineering/candidates/u1_generator_blank_delivery.py').read_bytes())==spec['candidate_sha256'];assert H((T/'test_construct212.py').read_bytes())==spec['test_sha256'];assert H((Q/'start.json.gz').read_bytes())==spec['source_checkpoint_gzip_sha256']
    expected,base=preflight();assert expected['sha256']==spec['candidate_checkpoint'] and base['sha256']==spec['source_checkpoint']
    last=expected; candidate={}; segs=[]
    for i,(a,b) in enumerate(zip(BOUNDS,BOUNDS[1:])):
        d=O/f'seg{i:02d}';start=load(d/'start.json.gz');assert _canonical_bytes(last)==_canonical_bytes(start);exact(start,C)
        last=load_end(d);exact(last,C);assert last['payload']['next_tick']==b
        for t,rr in state_rows(d):assert a<=t<b and t not in candidate;candidate[t]=rr
        segs.append(dict(start=a,end=b,start_sha=start['sha256'],end_sha=last['sha256']))
    assert list(candidate)==list(range(BOUNDS[0],BOUNDS[-1]))
    control_cp=load_end(F/'productive_relation_reception/run210/keep/seg00');control_pool=exact(control_cp,B);assert control_cp['payload']['next_tick']==BOUNDS[-1]
    actual_pool=exact(last,C);actual=_decode(last['payload']['pool_state']);control=_decode(control_cp['payload']['pool_state']);start=_decode(base['payload']['pool_state'])
    E=load(A/'events.json.gz');assert all(clean(v)==E[k][:len(v)] for k,v in control.items() if isinstance(v,list) and k!='generated_supplier_events');assert control['generated_supplier_events']==[]
    reference={}
    for t,rr in state_rows(A):
        if BOUNDS[0]-1<=t<BOUNDS[-1]:reference[t]=rr
        if t>=BOUNDS[-1]-1:break
    assert row(control_pool)==reference[BOUNDS[-1]-1];assert row(actual_pool)==candidate[BOUNDS[-1]-1];assert row(exact(base,B))==reference[BOUNDS[0]-1]
    # Match the actual known §210 production product/consumption via the prior CSVs.
    P=F/'productive_relation_reception';products=list(csv.DictReader((P/'products210.csv').open()));prod=list(csv.DictReader((P/'production210.csv').open()));assert any(x['address']=='61' and x['birth_word']=='0002' for x in products);assert [int(x['tick']) for x in prod if x['arm']=='keep' and x['parent']=='3']==[20011,20555]
    ev=[];diff=[];mat=[];first=None;first_parent=None;uids=co.Counter()
    for t,rr in candidate.items():
        cr=reference[t];a={r[0]:r for r in cr};b={r[0]:r for r in rr};changed=[u for u in sorted(a.keys()|b.keys()) if a.get(u)!=b.get(u)]
        if changed and first is None:first=t
        if a.get(2)!=b.get(2) and first_parent is None:first_parent=t
        for u in changed:uids[u]+=1
        diff.append(dict(tick=t,changed_uids=json.dumps(changed,separators=(',',':')),control_parent_ptr=a[2][7] if 2 in a else '',candidate_parent_ptr=b[2][7] if 2 in b else '',control_child3_filled=fill(a.get(3)),candidate_child3_filled=fill(b.get(3)),control_child3_live=int(a[3][5]) if 3 in a else '',candidate_child3_live=int(b[3][5]) if 3 in b else ''))
    for arm,states in [('control',reference),('candidate',candidate)]:
        for phase,tick in [('end',BOUNDS[-1]-1)]:
            for r in states[tick]:
                for j,v in enumerate(r[3]):mat.append(dict(arm=arm,phase=phase,tick=tick,uid=r[0],parent=r[1],address=j,band='content' if j<48 else 'program',value='' if v is None else v,filled=int(v is not None)))
    # All shared native list prefixes are immutable. Compare complete suffixes, not selected examples.
    ledgers=[]
    for k,v in sorted(start.items()):
        if not isinstance(v,list):continue
        a=clean(actual[k]);b=clean(control[k]);p=clean(v);assert a[:len(p)]==p and b[:len(p)]==p
        x=a[len(p):];y=b[len(p):];m=next((i for i,(aa,bb) in enumerate(zip(x,y)) if aa!=bb),min(len(x),len(y)))
        ledgers.append(dict(ledger=k,start_offset=len(p),control_suffix=len(y),candidate_suffix=len(x),equal_prefix=m,exact_equal=int(x==y)))
    # Certify each real redirected slot with native trace, provenance, source receipt and state boundaries.
    routes=actual['generator_blank_events'];rrs=[]
    for r in routes:
        t=r['tick'];u=r['parent'];c=r['child'];a=r['prior_destination'];j=r['destination'];v=r['value'];p=r['provenance_index'];s=r['source'];z=r['origin'];baseword=r['base'];w=r['word']
        hit=[x for x in actual['trace'] if (x['uid'],x['tick'],x['op'],x['arg'],x['pc'],x['ptr'],x['reg'],x['child'])==(u,t,2,0,r['pc'],j,v,c)];assert len(hit)==1
        pv=actual['provenance'][p];assert (pv['tick'],pv['writer'],pv['recipient'],pv['ptr'],pv['old'],pv['new'],pv['changed'],pv['selfwrite'])==(t,u,c,j,None,v,1,0)
        receipt=[x for x in actual['copy_checks'] if (x['tick'],x['writer'],x['recipient'],x['ptr'])==(t,u,c,j) and x['source']==s];assert len(receipt)==1 and not receipt[0]['actual_read']
        assert z in actual['selfwrites_all'] and z['tick']<t and z['changed'] and z['band']=='program';assert normalized(w,True)==(2,1)
        prev=lookup(candidate[t-1],c);post=lookup(candidate[t],c);assert prev and post and not prev[5] and prev[3][a]==v and prev[3][j] is None
        pm=list(prev[3]);pm[j]=v;assert pm==post[3] and fill(prev)==r['filled_before'] and fill(post)==r['filled_after']
        assert all(x is None or x==y for x,y in zip(prev[3][baseword:baseword+4],w));assert j>=baseword and j<baseword+4 and w[j-baseword]==v
        rr=lookup(reference[t-1],c);rpost=lookup(reference[t],c);pp=lookup(candidate[t],u);rp=lookup(reference[t],u)
        rrs.append(dict(tick=t,parent=u,child=c,original=a,destination=j,value=v,origin_tick=z['tick'],source_tick=s['tick'],generator_word=''.join(map(str,w)),before=r['filled_before'],after=r['filled_after'],control_coverage_before=fill(rr),control_coverage_after=fill(rpost),control_post_ptr=rp[7] if rp else '',candidate_post_ptr=pp[7] if pp else '',provenance_index=p,actual_read=0))
    def suffix(p,k):return [x for x in p[k][len(start[k]):]]
    births={};allocs={};selfwrites={}
    for arm,p in [('control',control),('candidate',actual)]:
        births[arm]=[list(x[:5]) for x in suffix(p,'events') if x[0]=='BIRTH'];allocs[arm]=[list(x) for x in suffix(p,'events') if x[0]=='ALLOC'];selfwrites[arm]=[x for x in suffix(p,'selfwrites_all') if x['changed'] and x['band']=='program']
        for x in suffix(p,'events'):
            if x[0] in ('ALLOC','BIRTH'):ev.append(dict(arm=arm,event=x[0],tick=x[1],parent=x[2],child=x[3],coverage=fill(lookup((reference if arm=='control' else candidate)[x[1]],x[3]))))
    # Exact first divergent control transition: old coverage advance is not a no-op.
    t=routes[0]['tick'];a=routes[0]['prior_destination'];u=routes[0]['parent'];child=routes[0]['child'];cb=[x for x in control['coverage_events'] if x['tick']==t and x['pair']==(u,child) and x['kind']=='advance'];nb=[x for x in actual['coverage_events'] if x['tick']==t and x['pair']==(u,child) and x['kind']=='advance'];assert len(cb)==1 and not nb
    control_trace=[x for x in control['trace'] if t<=x['tick']<=t+7 and x['uid']==u];candidate_trace=[x for x in actual['trace'] if t<=x['tick']<=t+7 and x['uid']==u]
    tr=[]
    for arm,rs in [('control',control_trace),('candidate',candidate_trace)]:
        for x in rs:tr.append(dict(arm=arm,**x))
    ct=[x for x in selfwrites['control'] if x['tick']==t+7 and x['writer']==u];nt=[x for x in selfwrites['candidate'] if x['tick']==t+7 and x['writer']==u];assert len(ct)==len(nt)==1 and ct[0]['ptr']!=nt[0]['ptr']
    result=dict(source_checkpoint=base['sha256'],candidate_start=expected['sha256'],candidate_end=last['sha256'],control_end=control_cp['sha256'],steps=len(candidate),segments=segs,first_difference=first,first_parent_difference=first_parent,changed_node_rows=dict(uids),routes=rrs,control_births=births['control'],candidate_births=births['candidate'],control_allocations=allocs['control'],candidate_allocations=allocs['candidate'],program_selfwrites={k:len(v) for k,v in selfwrites.items()},control_advance=cb[0],candidate_advance=nb,control_selfwrite_at_divergence=ct[0],candidate_selfwrite_at_divergence=nt[0],control_final=[dict(uid=r[0],parent=r[1],live=r[5],filled=fill(r),pc=r[6],ptr=r[7]) for r in reference[BOUNDS[-1]-1]],candidate_final=[dict(uid=r[0],parent=r[1],live=r[5],filled=fill(r),pc=r[6],ptr=r[7]) for r in candidate[BOUNDS[-1]-1]],matrix_rows=len(mat),compared_ledgers=len(ledgers),equal_ledgers=sum(x['exact_equal'] for x in ledgers),other_new_supplier_routes=len(actual['generated_supplier_events']),control_causal_birth_regression=False,new_machine_accepted=False,analysis_ticks=0)
    write(out/'routes212.csv',rrs);write(out/'row_comparison212.csv',diff);write(out/'matrix212.csv',mat);write(out/'ledger_comparison212.csv',ledgers);write(out/'production212.csv',ev);write(out/'divergent_trace212.csv',tr)
    (out/'verified212.json').write_text(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':verify(sys.argv[1])
