"""One withdrawal at formation of inherited writer condition, not its later consumption."""
import csv, gzip, json, os, sys
from pathlib import Path
from collections import Counter
from hashlib import sha256
import run181 as r
from engineering.candidates import u1_witnessed_production_roles as w
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as Base
from asm_core._bootstrap.isa import decode_code
ROOT=Path(os.environ['ASM_ROOT']); RAW=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/environment_certificate_causal/run191'; PREV=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/inherited_writer_condition/run196'; OUT=Path(__file__).parent/'run197'

def checkraw(path):
    for line in (path/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1); p=path/n
        assert r.H(p.read_bytes() if p.exists() else gzip.decompress((path/(n+'.gz')).read_bytes()))==h,n

def snap(p,name):
    cp=r.capture_checkpoint(p,run_id='197-'+name);r.exact(cp,r._decode(cp['payload']['pool_state']),Base);r.gz(OUT/(name+'.json.gz'),r._canonical_bytes(cp));return cp

def collect(ev, pair):
    b=[x for x in ev['events'] if x[0]=='BIRTH' and x[2:4]==pair]; uid=pair[1]; rows=sorted([x for k in ('trace','flow_events') for x in ev[k] if x['uid']==uid],key=lambda x:x['tick']);return {'birth':b,'executions':rows,'alloc':[x for x in ev['events'] if x[0]=='ALLOC' and x[2]==uid],'deliveries':[x for x in ev['delivery_events'] if x['kind']=='advance' and x['pair'][0]==uid],'births':[x[:5] for x in ev['events'] if x[0]=='BIRTH'],'contracts':[x for x in ev['production_role_events'] if x['kind']=='contract' and x['pair']==pair]}

def main():
    checkraw(RAW);checkraw(PREV)
    spec=r.load(PREV/'status.json')['spec']; pair=spec['pair']; addr=spec['address']; val=spec['value']; t=spec['condition_created']; end=68488
    ref=r.load(RAW/'events.json.gz'); contract,=[x for x in ref['production_role_events'] if x['kind']=='contract' and x['pair']==pair];assert contract['tick']==t and dict(contract['cells'])[addr]==val
    cp=r.load(RAW/'start.json.gz'); p=r.exact(cp,r._decode(r.verify_checkpoint(cp)['pool_state']),Base); assert p._next_tick==57344
    OUT.mkdir(); first=None;diff=0; hit=[]; peak=0; common=None
    original=w.production_contract
    def withdrawal(parent,child,source,trace,events,tick):
        c=original(parent,child,source,trace,events,tick)
        if [parent.uid,child.uid]==pair and tick==t and c is not None:
            assert not hit and parent.mem[addr]==val==dict(c['cells'])[addr] and child.mem[addr] is None
            old=c['cells'];c=dict(c);c['cells']=[x for x in old if x[0]!=addr];assert len(old)==len(c['cells'])+1
            hit.append({'tick':tick,'pair':pair,'address':addr,'value':val,'before':old,'after':c['cells']})
        return c
    with gzip.open(OUT/'states.jsonl.gz','wt') as states,gzip.open(OUT/'attempts.jsonl.gz','wt') as log:
        for seg in range(2):
            with gzip.open(RAW/f'seg{seg:02d}/states.jsonl.gz','rt') as f:
                for line in f:
                    tick,old=json.loads(line);assert tick==p._next_tick
                    if tick==t:
                        common=snap(p,'common'); assert p.nodes[pair[0]].mem[addr]==val and tuple(pair) not in p.production_contracts
                    count=len(p.trace)+len(p.flow_events);log.write(r.enc(['attempt',tick])+'\n')
                    if tick==t:w.production_contract=withdrawal
                    try:p.step(tick)
                    finally:w.production_contract=original
                    log.write(r.enc(['done',tick])+'\n');now=r.row(p);states.write(r.enc([tick,now])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-count);assert max(peak,len(now))<=p.capacity
                    if now!=old:
                        diff+=1
                        if first is None:first=tick
                        assert tick>=t
    assert p._next_tick==end and len(hit)==1 and common
    cp_end=snap(p,'end');ev={k:json.loads(r.enc(v)) for k,v in vars(p).items() if isinstance(v,list)};r.gz(OUT/'events.json.gz',r._canonical_bytes(ev));a,b=collect(ref,pair),collect(ev,pair)
    changes=[]
    if a['birth'] and b['birth']:
        for pc in range(11):
            old=a['birth'][0][5][4*pc:4*pc+4];new=b['birth'][0][5][4*pc:4*pc+4]
            if old!=new:
                changes.append({'pc':pc,'old':old,'new':new,'old_decode':decode_code(old),'new_decode':decode_code(new),'old_first':next((x for x in a['executions'] if x['pc']==pc),None),'new_first':next((x for x in b['executions'] if x['pc']==pc),None)})
    result={'spec':spec,'hit':hit,'first_node_difference':first,'different_node_ticks':diff,'steps':end-57344,'shared_prefix_steps':t-57344,'peak':peak,'common':common['sha256'],'end':cp_end['sha256'],'changed_words':changes,'control':{k:v for k,v in a.items() if k!='executions'},'withdrawal':{k:v for k,v in b.items() if k!='executions'}}
    r.write(OUT/'result.json',result)
    with (OUT/'words.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['pc','old_word','new_word','old_decode','new_decode','old_first','new_first']);writer.writerows([[c['pc'],r.enc(c['old']),r.enc(c['new']),r.enc(c['old_decode']),r.enc(c['new_decode']),r.enc(c['old_first']),r.enc(c['new_first'])] for c in changes])
    (OUT/'SHA256SUMS').write_text(''.join(f'{r.H(gzip.decompress(x.read_bytes()) if x.suffix==".gz" else x.read_bytes())}  {x.name[:-3] if x.suffix==".gz" else x.name}\n' for x in sorted(OUT.iterdir())))
    print(r.enc({k:v for k,v in result.items() if k not in ('control','withdrawal')}));print('arms',[(len(x['birth']),len(x['alloc']),len(x['deliveries']),len(x['births'])) for x in (a,b)])
if __name__=='__main__':main()
