"""Reuse frozen interfaces on sealed §83 evidence; no machine step or physical change."""
import collections,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'relation_branch'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_relation_branch import RelationBranchPool
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint
from state_matrix import capture_node_tables,write_table,read_memory_csv,MEMORY_FIELDS,EXECUTION_FIELDS
from state_runtime import capture_runtime_rows,capture_relation_rows,RUNTIME_FIELDS,RELATION_FIELDS
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=json.loads((OLD/'protocol83.json').read_text());out={}
for arm in ('original','reversed'):
    d=OLD/arm
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,f=line.split();assert H(d/f)==h
    tape=(ROOT/spec['inputs'][arm]['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['inputs'][arm]['sha256']
    r=json.loads((d/'result.json').read_text());ev=json.load(gzip.open(d/'events.json.gz'))
    births=[e for e in ev['events'] if e[0]=='BIRTH']; assert births==r['births']
    target={4096,16384}|{b[1] for b in births}; rows={}
    with gzip.open(d/'states.jsonl.gz','rt') as f:
        for line in f:
            t,n=json.loads(line)
            if t in target:rows[t]=n
    cuts=[]
    for t in (4096,16384):
        cp=read_checkpoint(d/f'cp_{t}.json')
        pool=restore_checkpoint(RelationBranchPool(spec['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),cp)
        assert capture_checkpoint(pool,run_id=cp['payload']['run_id'])==cp
        m,e=capture_node_tables(pool,run_id=arm,tick=t);rt=capture_runtime_rows(pool,run_id=arm,tick=t);rel=capture_relation_rows(pool,run_id=arm,tick=t)
        for name,data,fields in [('memory',m,MEMORY_FIELDS),('execution',e,EXECUTION_FIELDS),('runtime',rt,RUNTIME_FIELDS),('relations',rel,RELATION_FIELDS)]:write_table(P/f'{arm}_{t}_{name}.csv',data,fields)
        uids,mat=read_memory_csv(P/f'{arm}_{t}_memory.csv'); assert uids==tuple(n[0] for n in rows[t]); assert mat==tuple(tuple(n[3]) for n in rows[t])
        assert capture_checkpoint(pool,run_id=cp['payload']['run_id'])==cp
        cuts.append(dict(tick=t,nodes=len(uids),nulls=sum(v is None for row in mat for v in row),relations=len(rel),runtime=len(rt),checkpoint_exact=True,observer_noninterference=True))
    transactions=[]
    for b in births:
        _,t,parent,child,depth,program=b
        birthnode=next(n for n in rows[t] if n[0]==child);assert birthnode[3][48:]==program
        checks=[x for x in ev['copy_checks'] if x['writer']==parent and x['recipient']==child and x['tick']<=t and x['actual_read']]
        values=collections.Counter(x['source']['value'] for x in checks); by=collections.defaultdict(set)
        for x in checks:by[x['ptr']].add(x['source']['value'])
        transactions.append(dict(tick=t,parent=parent,child=child,checks=len(checks),addresses=len(by),values=[values[i] for i in range(3)],variable_addresses=sorted(a for a,v in by.items() if len(v)>1)))
    out[arm]=dict(cuts=cuts,transactions=transactions)
print(json.dumps(dict(arms=out,machine_steps=0,scope='sealed checkpoints and validated transfer records only; no new function or complete dynamic equivalence'),sort_keys=True,separators=(',',':')))
