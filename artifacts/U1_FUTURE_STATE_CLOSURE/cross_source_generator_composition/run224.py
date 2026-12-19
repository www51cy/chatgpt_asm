"""One fixed discriminating engineering suffix; inherit sealed §223 state."""
import csv,gzip,hashlib,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=T.parents[2]
for d in ('generator_supplier_coexistence','production_opportunity_closure'):sys.path.insert(0,str(F/d))
from run206 import exact, load, row, step
from segment205 import segment,load_end
from checkpoint import capture_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_ancestral_relation_composition import AncestralRelationCompositionPool as Base
from engineering.candidates.u1_cross_source_generator import CrossSourceGeneratorPool as C,cross_source_operand
from asm_core._bootstrap.isa import decode_code
from types import SimpleNamespace
H=lambda b:hashlib.sha256(b).hexdigest(); O=T/'run224'; A=F/'coexisting_branch_condition/run200'; S=F/'ancestral_relation_composition/run223'; P=F/'productive_supplier_writer'
def archived_opportunities(e):
    ws=[w for w in e['selfwrites_all'] if w['ptr']>=48 and w['changed']]; ts={w['tick']-1 for w in ws}; rows={}
    for line in gzip.open(A/'states.jsonl.gz','rt'):
        t,ns=json.loads(line)
        if t in ts: rows[t]={r[0]:r for r in ns}
    hits=[]
    for w in ws:
        t,u,a=w['tick'],w['writer'],w['ptr'];q=[c for c in e['copy_checks'] if (c['tick'],c['writer'],c['recipient'],c['ptr'])==(t,u,u,a)]
        if len(q)!=1 or not q[0]['source'] or q[0]['source']['op']!=6:continue
        tr=[x for x in e['trace'] if x['tick']==t and x['uid']==u and x['op']==2 and x['arg']==1 and x['ptr']==a]
        if len(tr)!=1:continue
        n0=rows.get(t-1,{}).get(u);c0=rows.get(t-1,{}).get(tr[0]['child'])
        if not n0 or not c0 or c0[5] or not n0[5] or n0[3][a]!=w['old']:continue
        # Conservative preceding boundary fixture, only when no same-tick gate or other native slot for these nodes.
        if any(x['tick']==t and x['uid'] in (u,c0[0]) and x['changed'] for x in e['generic_writes']):continue
        if sum(x['tick']==t and x['uid']==u for x in e['trace'])!=1:continue
        n=SimpleNamespace(uid=u,live=True,halt=False,fault=False,pc=tr[0]['pc'],ptr=a,reg=w['new'],mem=n0[3],child=c0[0]);c=SimpleNamespace(uid=c0[0],live=False,parent=u,mem=c0[3])
        pool=SimpleNamespace(pair_only=True,normalize_operands=True,mode='repair',nodes={u:n,c.uid:c},reg_source={u:q[0]['source']},**{k:[x for x in e[k] if x['tick']<t] for k in ('trace','provenance','generic_writes','copy_checks')})
        hit=cross_source_operand(pool,n,t)
        if hit:
            _,native,prod,source=hit;base=48+4*((a-48)//4);word=n.mem[base:base+4];old=word.copy();old[a-base]=n.reg;new=old.copy();new[a-base]=(n.reg+c.mem[a])%3
            hits.append(dict(tick=t,uid=u,child=c.uid,ptr=a,product_tick=prod['tick'],product_read=source['tick'],product_address=source['ptr'],product_value=prod['new'],native_load=native['tick'],native_value=n.reg,old_word=''.join(map(str,word)),control_word=''.join(map(str,old)),candidate_word=''.join(map(str,new)),control_decode=list(decode_code(old)),candidate_decode=list(decode_code(new))))
    return hits

def preflight():
    for line in (A/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1); q=A/name;assert H(q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes()))==h
    e=load(A/'events.json.gz');hits=archived_opportunities(e);assert len(hits)==1 and hits[0]['tick']==16933 and hits[0]['control_decode']==[6,7] and hits[0]['candidate_decode']==[6,4],hits
    v=json.loads((P/'verified209.json').read_text());assert [v['results'][k]['coverage'] for k in ('both','supplier_revert','writer_revert','both_revert')]==[92,31,21,22]
    chains=list(csv.DictReader((P/'chains209.csv').open()));assert any(x['arm']=='both' and x['source_tick']=='17729' and x['write_tick']=='17730' and x['last_changed_provenance']=='1' for x in chains)
    cp=load_end(S/'seg03');p=exact(cp,Base);assert p._next_tick==16384 and not p.ancestral_relation_events
    assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='ancestral_relation_events')
    for line in gzip.open(A/'states.jsonl.gz','rt'):
        t,ns=json.loads(line)
        if t==16383:assert ns==row(p);break
    for i in (4,5):
        prev=load_end(S/f'seg{i-1:02d}');cur=load(S/f'seg{i:02d}/start.json.gz');assert _canonical_bytes(prev)==_canonical_bytes(cur);load_end(S/f'seg{i:02d}')
    p.__class__=C;p.cross_source_events=[];start=capture_checkpoint(p,run_id='224-cross-source-generator');exact(start,C)
    s0=_decode(cp['payload']['pool_state']);s1=_decode(start['payload']['pool_state']);assert s1.pop('cross_source_events')==[] and s1==s0 and start['payload']['nodes']==cp['payload']['nodes'] and start['payload']['rng_state']==cp['payload']['rng_state']
    return start,cp,hits
if __name__=='__main__':
    arg=sys.argv[1]
    if arg=='preflight':
        a,b,h=preflight();print(json.dumps(dict(start=a['sha256'],base=b['sha256'],tape=a['payload']['input_tape_sha256'],mro=a['payload']['pool_mro'],opportunities=h),sort_keys=True));sys.exit(0)
    proto=json.loads((T/'PREREG224.json').read_text());assert H(Path(__file__).read_bytes())==proto['runner_sha256'] and H((R/'engineering/candidates/u1_cross_source_generator.py').read_bytes())==proto['candidate_sha256']
    if arg=='prepare':
        a,b,h=preflight();assert a['sha256']==proto['start_checkpoint'] and b['sha256']==proto['base_checkpoint'];O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(a),mtime=0));print(a['sha256'],flush=True)
    else:
        i=int(arg);start,end=proto['bounds'][i:i+2];prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz');assert cp['payload']['next_tick']==start
        if not i:assert cp['sha256']==proto['start_checkpoint']
        result=segment(O/f'seg{i:02d}',cp,end,lambda c:exact(c,C),row,step,limit=2048,prior=prev);print(json.dumps(dict(end=end,checkpoint=result['sha256'],compositions=len(_decode(result['payload']['pool_state'])['cross_source_events']))),flush=True)
