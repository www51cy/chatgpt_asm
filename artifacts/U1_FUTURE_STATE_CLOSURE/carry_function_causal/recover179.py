"""Matched first-carry withdrawal; one common replay and two fixed suffix arms."""
import sys,json,gzip,hashlib,csv
from pathlib import Path
T=Path(__file__).resolve().parent
P=T.parent/'productive_contribution_carry'
sys.path.insert(0,str(P))
from run178 import preflight,exact,row,enc,load
from checkpoint import capture_checkpoint,_canonical_bytes
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool as Pool
CUT,END=67797,68488
OUT=T/'run179_recovered'
def dump(p,x):p.write_text(enc(x)+'\n')
def gz(p,x):p.write_bytes(gzip.compress(_canonical_bytes(x),mtime=0))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p,s,opening,meta=preflight(); original=load(P/'run178/end.json.gz'); archived=load(P/'run178/events.json.gz')
    assert opening['sha256']=='236394d6849fe43932cb5cd4db29bae2be5de04d488b60109b44dd629b0a95a4'
    initial_offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    OUT.mkdir(exist_ok=True)
    if not (OUT/'identity.json').exists():dump(OUT/'identity.json',dict(input_commit='02f659baaf631be327309f47dc6f01413a1f2450',cut=CUT,end=END,source=meta,runner_sha=sha(Path(__file__))))
    # Retain exact complete checkpoint at each bounded recovery slice.
    checkpoints=sorted(OUT.glob('prefix_*.json.gz')); start=0
    if checkpoints:
        c=load(checkpoints[-1]);start=c['payload']['next_tick'];p=exact(c,s,Pool)
    if start<CUT:
        stop=min(CUT,start+8192)
        with gzip.open(P/'run178/states.jsonl.gz','rt') as ref,gzip.open(OUT/f'prefix_{start:05d}_{stop:05d}.jsonl.gz','wt') as log:
            for _ in range(start):next(ref)
            for t in range(start,stop):
                log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');assert [t,row(p)]==json.loads(next(ref)),t
        c=capture_checkpoint(p,run_id='179-common-cut');exact(c,s,Pool);gz(OUT/f'prefix_{stop:05d}.json.gz',c)
        print(json.dumps(dict(prefix_complete=stop,checkpoint=c['sha256'])),flush=True);return
    cp=capture_checkpoint(p,run_id='179-common-cut');gz(OUT/'cut.json.gz',cp)
    offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    assert len(p.carry_events)==0 and p.delivery_address_events[-1]['tick']==67796
    assert p.address_token[(13,14)]==(67796,83) and p.delivery_cursor[(13,14)]==22
    with gzip.open(P/'run178/states.jsonl.gz','rt') as ref:
        for _ in range(CUT):next(ref)
        refrows=[json.loads(line) for line in ref];assert len(refrows)==END-CUT
    del p
    results={};states={};ev={};method=Pool._prune_address
    for name in ('keep','withdraw'):
        arm=OUT/name;arm.mkdir();p=exact(cp,s,Pool);assert _canonical_bytes(capture_checkpoint(p,run_id='179-common-cut'))==_canonical_bytes(cp)
        interventions=[]
        def wrap(self,tick):
            before=len(self.carry_events);method(self,tick)
            if tick==CUT and len(self.carry_events)>before:
                assert len(self.carry_events)==before+1 and not interventions
                c=self.carry_events[-1];pair=tuple(c['pair']);assert c==archived['carry_events'][0] or json.loads(enc(c))==archived['carry_events'][0]
                assert self.delivery_cursor[pair]==c['after']
                self.delivery_cursor[pair]=c['before'];interventions.append(dict(event=c.copy(),restored=c['before']))
        if name=='withdraw':Pool._prune_address=wrap
        peak=0;rows=[]
        try:
            with gzip.open(arm/'states.jsonl.gz','wt') as f,gzip.open(arm/'attempts.jsonl.gz','wt') as j:
                for t in range(CUT,END):
                    before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',t])+'\n');p.step(t);j.write(enc(['done',t])+'\n');r=[t,row(p)];rows.append(r);f.write(enc(r)+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
                    if name=='keep':assert r==refrows[t-CUT],t
        finally:Pool._prune_address=method
        end=capture_checkpoint(p,run_id='178-terminal');exact(end,s,Pool);gz(arm/'end.json.gz',end)
        if name=='keep':assert _canonical_bytes(end)==_canonical_bytes(original),'full terminal parity'
        assert len(interventions)==(name=='withdraw');dump(arm/'intervention.json',interventions)
        events={k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)};gz(arm/'events.json.gz',events)
        if name=='keep':assert all(json.loads(enc(v))==archived[k][offsets[k]-initial_offsets[k]:] for k,v in events.items()),'event parity'
        results[name]=dict(peak=peak,births=[x for x in events['events'] if x[0]=='BIRTH'],deliveries=len([v for v in events['delivery_events'] if v['kind']=='advance']),carries=len(events['carry_events']),formations=len(events['delivery_address_events']),terminal=end['sha256'],interventions=len(interventions));states[name]=rows;ev[name]=events
    a,b=states['keep'],states['withdraw'];first=lambda pred:next((x[0] for x,y in zip(a,b) if pred(x[1],y[1])),None)
    mem=lambda x:[(n[0],n[3]) for n in x];terminal=[]
    for x,y in zip(a[-1][1],b[-1][1]):
        assert x[0]==y[0];terminal.append(dict(uid=x[0],live=[x[5],y[5]],coverage=[sum(v is not None for v in n[3]) for n in (x,y)],missing=[[i for i,v in enumerate(n[3]) if v is None] for n in (x,y)],changed=sum(v!=w for v,w in zip(x[3],y[3]))))
    # Compare actual source reads from native supply receipts, not addresses alone.
    def sources(e):return [(v['tick'],v['pair'],v['source']['tick'],v['source']['op'],v['source']['pc'],v['source']['ptr'],v['source']['value']) for v in e['delivery_events'] if v['kind']=='advance']
    def readslots(e):return [(v['tick'],v['uid'],v['pc'],v['op'],v['arg']) for v in e['trace'] if v['op'] in (1,6)]
    sa,sb=map(sources,(ev['keep'],ev['withdraw']));ra,rb=map(readslots,(ev['keep'],ev['withdraw']))
    with (OUT/'sources.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['arm','write_tick','pair','source_tick','op','pc','ptr','value']);w.writerows([name,*r] for name,ss in [('keep',sa),('withdraw',sb)] for r in ss)
    summary=dict(common_prefix=CUT,suffix_per_arm=END-CUT,cut_sha=cp['sha256'],keep_full_terminal_parity=True,keep_event_parity=True,arms=results,first_node_difference=first(lambda x,y:x!=y),first_memory_difference=first(lambda x,y:mem(x)!=mem(y)),terminal=terminal,source_receipts_equal=sa==sb,source_value_sequence_equal=[(x[0],x[-1]) for x in sa]==[(x[0],x[-1]) for x in sb],native_read_slots_equal=ra==rb,first_source_difference=next(([x,y] for x,y in zip(sa,sb) if x!=y),None),first_value_difference=next(([x,y] for x,y in zip(sa,sb) if (x[0],x[-1])!=(y[0],y[-1])),None))
    dump(OUT/'result.json',summary);(OUT/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(OUT)}\n' for f in sorted(OUT.rglob('*')) if f.is_file() and f.name!='SHA256SUMS'));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
